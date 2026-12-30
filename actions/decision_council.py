"""decision_council.py — real parallel expert review for design/architecture decisions.

Unlike the legacy simulated swarm coordinator, every expert here performs an
actual LLM call (FreeLLM pool first, then Gemini/unified fallback). The council
returns structured trade-offs, open questions and a moderator synthesis so
Ultron can advise on design/architecture decisions with evidence instead of
placeholder output. Nothing is written to disk, Supabase or vector memory.
"""
from __future__ import annotations

import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

_BASE_DIR = Path(__file__).resolve().parent.parent
if str(_BASE_DIR) not in sys.path:
    sys.path.insert(0, str(_BASE_DIR))

PROJECT_ROOT = _BASE_DIR.parent

DEFAULT_EXPERTS = ("architecture", "ux", "security", "delivery")
MAX_EXPERTS = 5
_DEFAULT_TIMEOUT = 60


EXPERT_ROLES: dict[str, dict[str, str]] = {
    "architecture": {
        "name": "Principal Software Architect",
        "focus": (
            "system design, modularity, maintainability, scalability, integration boundaries, "
            "technical debt and reversibility"
        ),
    },
    "ux": {
        "name": "Senior UX/Product Designer",
        "focus": (
            "user goals, flow simplicity, clarity, accessibility, cognitive load, onboarding, "
            "feedback loops and error recovery"
        ),
    },
    "security": {
        "name": "Security & Privacy Engineer",
        "focus": (
            "threat model, authentication/authorization, secret handling, data exposure, "
            "dependency risk, auditability and fail-closed behavior"
        ),
    },
    "delivery": {
        "name": "Delivery & Cost Engineer",
        "focus": (
            "effort, time-to-value, operational cost, dependencies, rollout risk, "
            "rollback path and maintainability by a small team"
        ),
    },
    "qa": {
        "name": "QA & Reliability Engineer",
        "focus": (
            "testability, failure modes, observability, determinism, regression risk, "
            "edge cases and acceptance criteria"
        ),
    },
}

_ROLE_ALIASES = {
    "architect": "architecture",
    "architektur": "architecture",
    "tech": "architecture",
    "design": "ux",
    "designer": "ux",
    "product": "ux",
    "ui": "ux",
    "uiux": "ux",
    "ui_ux": "ux",
    "safety": "security",
    "sicherheit": "security",
    "privacy": "security",
    "datenschutz": "security",
    "cost": "delivery",
    "kosten": "delivery",
    "aufwand": "delivery",
    "ops": "delivery",
    "devops": "delivery",
    "quality": "qa",
    "test": "qa",
    "tests": "qa",
    "reliability": "qa",
    "zuverlaessigkeit": "qa",
}


def _normalize_language(value: str, question: str = "") -> str:
    raw = str(value or "").strip().lower()
    if raw.startswith("en"):
        return "en"
    if raw.startswith("de"):
        return "de"
    low = f" {question or ''} ".lower()
    if not low.strip():
        return "de"
    german_markers = (
        " der ", " die ", " das ", " und ", " oder ", " für ", " fuer ", " mit ",
        " ist ", " sind ", " soll ", " sollen ", " wir ", " ich ", " nicht ",
        " entscheidung ", " welche ", " welcher ", " welches ", " wie ",
        " architektur ", " vorteile ", " nachteile ", " abwägen ", " abwaegen ",
    )
    if any(marker in low for marker in german_markers) or any(ch in low for ch in "äöüß"):
        return "de"
    return "en"


def _normalize_roles(raw: Any, lang: str) -> list[str]:
    if raw is None or raw == "":
        return list(DEFAULT_EXPERTS)
    if isinstance(raw, str):
        items = [part.strip() for part in re.split(r"[,;/]+", raw) if part.strip()]
    elif isinstance(raw, (list, tuple, set)):
        items = [str(part).strip() for part in raw if str(part).strip()]
    else:
        items = []
    roles: list[str] = []
    for item in items:
        key = item.lower().strip().replace("-", "_").replace(" ", "_")
        key = _ROLE_ALIASES.get(key, key)
        if key in EXPERT_ROLES and key not in roles:
            roles.append(key)
    return roles[:MAX_EXPERTS]


def _normalize_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        items = [part.strip(" -•\t") for part in value.splitlines() if part.strip(" -•\t")]
        if len(items) <= 1:
            items = [part.strip() for part in re.split(r"[,;]+", value) if part.strip()]
    elif isinstance(value, (list, tuple, set)):
        items = [str(part).strip() for part in value if str(part).strip()]
    else:
        items = [str(value).strip()]
    out: list[str] = []
    for item in items:
        if item and item not in out:
            out.append(item)
    return out


def _clip(text: Any, limit: int) -> str:
    clean = " ".join(str(text or "").split())
    if len(clean) > limit:
        return clean[: max(1, limit - 1)].rstrip() + "…"
    return clean


def _short_list(items: Any, limit: int = 2, item_chars: int = 80) -> str:
    values = _normalize_list(items)
    if not values:
        return ""
    shown = [_clip(v, item_chars) for v in values[:limit]]
    return "; ".join(shown)


def _as_float(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if number > 1.0 and number <= 100.0:
        number /= 100.0
    return round(max(0.0, min(1.0, number)), 2)


def _parse_json_object(text: str) -> dict[str, Any] | None:
    raw = str(text or "").strip()
    if not raw:
        return None
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.IGNORECASE)
        raw = re.sub(r"\s*```$", "", raw)
    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    try:
        data = json.loads(raw[start : end + 1])
    except Exception:
        return None
    return data if isinstance(data, dict) else None


def _read_project_context(lang: str, limit_chars: int = 5200) -> str:
    docs = PROJECT_ROOT / "docs"
    order = ["PROJECT_KNOWLEDGE_EN.md", "PROJECT_KNOWLEDGE.md"] if lang == "en" else [
        "PROJECT_KNOWLEDGE.md", "PROJECT_KNOWLEDGE_EN.md",
    ]
    parts: list[str] = []
    for name in order:
        path = docs / name
        if not path.is_file():
            continue
        try:
            parts.append(f"[{name}]\n{path.read_text(encoding='utf-8')[:4000].strip()}")
        except OSError:
            continue
        break
    briefing = _BASE_DIR / "core" / "project_briefing.md"
    if briefing.is_file():
        try:
            parts.append(f"[project_briefing.md]\n{briefing.read_text(encoding='utf-8')[:1500].strip()}")
        except OSError:
            pass
    return "\n\n".join(parts)[:limit_chars]


def _call_llm(system: str, user: str, timeout: int) -> tuple[bool, str, str]:
    """Make one real LLM call. Returns (ok, text_or_error, source)."""
    errors: list[str] = []
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
    try:
        from core import backends

        ok, text = backends.free_llm_chat(messages, timeout=timeout)
        if ok and str(text or "").strip():
            return True, str(text).strip(), "FreeLLM"
        errors.append(f"FreeLLM: {_clip(text, 160)}")
    except Exception as exc:
        errors.append(f"FreeLLM: {type(exc).__name__}: {_clip(exc, 120)}")

    try:
        from core import gemini

        text = gemini.text(
            f"{system}\n\n{user}",
            tier=gemini.SMART,
            timeout_ms=min(90_000, max(15_000, timeout * 1000)),
        )
        if str(text or "").strip():
            return True, str(text).strip(), "Gemini/Unified"
        errors.append("Gemini/Unified: empty")
    except Exception as exc:
        errors.append(f"Gemini/Unified: {type(exc).__name__}: {_clip(exc, 120)}")

    try:
        from core import llm_client

        text = llm_client.call_unified_text(user, system=system, timeout=timeout)
        if str(text or "").strip():
            return True, str(text).strip(), "Unified"
        errors.append("Unified: empty")
    except Exception as exc:
        errors.append(f"Unified: {type(exc).__name__}: {_clip(exc, 120)}")

    return False, " | ".join(errors[:3]) or "no LLM route available", "none"


def _expert_prompt(
    role_key: str,
    question: str,
    options: list[str],
    context: str,
    project_context: str,
    lang: str,
) -> tuple[str, str]:
    role = EXPERT_ROLES[role_key]
    language_rule = "German" if lang == "de" else "English"
    system = (
        f"You are the {role['name']} on an executive decision council. "
        f"Focus strictly on: {role['focus']}. "
        "Be concrete and critical; no generic filler or invented facts. "
        "If a key fact is missing, put it under open_questions instead of guessing. "
        f"Write all values in {language_rule}. Return ONLY one valid JSON object, no markdown."
    )
    options_block = "\n".join(f"- {opt}" for opt in options) if options else "- (not explicitly listed)"
    user = (
        f"Decision question:\n{question}\n\n"
        f"Candidate options:\n{options_block}\n\n"
        f"Constraints / user context:\n{context or '(none provided)'}\n\n"
        f"Authoritative project context:\n{project_context or '(none available)'}\n\n"
        "Return JSON with exactly these keys:\n"
        "{\n"
        '  "stance": "support | oppose | neutral | conditional",\n'
        '  "recommended_option": "short option name",\n'
        '  "confidence": 0.0,\n'
        '  "summary": "2-3 sentence assessment",\n'
        '  "pros": ["..."],\n'
        '  "cons": ["..."],\n'
        '  "risks": ["..."],\n'
        '  "open_questions": ["..."]\n'
        "}"
    )
    return system, user


def _normalize_assessment(data: dict[str, Any] | None, raw_text: str) -> dict[str, Any]:
    if not isinstance(data, dict):
        return {
            "stance": "unknown",
            "recommended_option": "",
            "confidence": None,
            "summary": _clip(raw_text, 420),
            "pros": [],
            "cons": [],
            "risks": [],
            "open_questions": [],
            "parse_error": True,
        }
    stance = str(data.get("stance") or "unknown").strip().lower()
    if stance not in ("support", "oppose", "neutral", "conditional"):
        stance = "unknown"
    return {
        "stance": stance,
        "recommended_option": _clip(data.get("recommended_option"), 100),
        "confidence": _as_float(data.get("confidence")),
        "summary": _clip(data.get("summary"), 420),
        "pros": _normalize_list(data.get("pros"))[:4],
        "cons": _normalize_list(data.get("cons"))[:4],
        "risks": _normalize_list(data.get("risks"))[:4],
        "open_questions": _normalize_list(data.get("open_questions"))[:4],
        "parse_error": False,
    }


def _run_expert(
    role_key: str,
    question: str,
    options: list[str],
    context: str,
    project_context: str,
    lang: str,
    timeout: int,
) -> dict[str, Any]:
    role = EXPERT_ROLES[role_key]
    system, user = _expert_prompt(role_key, question, options, context, project_context, lang)
    started = time.monotonic()
    ok, text, source = _call_llm(system, user, timeout)
    elapsed_ms = round((time.monotonic() - started) * 1000)
    if not ok:
        return {
            "role": role_key,
            "role_name": role["name"],
            "ok": False,
            "provider": source,
            "error": _clip(text, 240),
            "elapsed_ms": elapsed_ms,
        }
    assessment = _normalize_assessment(_parse_json_object(text), text)
    return {
        "role": role_key,
        "role_name": role["name"],
        "ok": True,
        "provider": source,
        "elapsed_ms": elapsed_ms,
        **assessment,
    }


def _synthesis_prompt(
    question: str,
    options: list[str],
    context: str,
    results: list[dict[str, Any]],
    lang: str,
) -> tuple[str, str]:
    language_rule = "German" if lang == "de" else "English"
    system = (
        "You are the neutral chair of an expert decision council. Weigh the expert "
        "assessments, resolve disagreements explicitly, and recommend one option or a "
        "clearly defined hybrid. Never invent facts beyond the supplied assessments. "
        f"Write all values in {language_rule}. Return ONLY one valid JSON object, no markdown."
    )
    packed = []
    for item in results:
        if not item.get("ok"):
            continue
        packed.append({
            "role": item["role"],
            "stance": item.get("stance"),
            "recommended_option": item.get("recommended_option"),
            "confidence": item.get("confidence"),
            "summary": item.get("summary"),
            "pros": item.get("pros"),
            "cons": item.get("cons"),
            "risks": item.get("risks"),
            "open_questions": item.get("open_questions"),
        })
    options_block = "\n".join(f"- {opt}" for opt in options) if options else "- (not explicitly listed)"
    user = (
        f"Decision question:\n{question}\n\n"
        f"Candidate options:\n{options_block}\n\n"
        f"Constraints / user context:\n{context or '(none provided)'}\n\n"
        f"Expert assessments:\n{json.dumps(packed, ensure_ascii=False, indent=2)}\n\n"
        "Return JSON with exactly these keys:\n"
        "{\n"
        '  "recommended_option": "short option name or hybrid",\n'
        '  "confidence": 0.0,\n'
        '  "rationale": "why this wins, 2-4 sentences",\n'
        '  "tradeoffs": ["..."],\n'
        '  "conditions": ["..."],\n'
        '  "next_steps": ["..."]\n'
        "}"
    )
    return system, user


def _fallback_synthesis(results: list[dict[str, Any]], lang: str) -> dict[str, Any]:
    ok_results = [r for r in results if r.get("ok")]
    counts: dict[str, int] = {}
    for item in ok_results:
        option = str(item.get("recommended_option") or "").strip().lower()
        if option:
            counts[option] = counts.get(option, 0) + 1
    best = max(counts, key=counts.get) if counts else ""
    original = next(
        (r.get("recommended_option") for r in ok_results
         if str(r.get("recommended_option") or "").strip().lower() == best and r.get("recommended_option")),
        "",
    )
    confidences = [r["confidence"] for r in ok_results if isinstance(r.get("confidence"), (int, float))]
    confidence = round(sum(confidences) / len(confidences), 2) if confidences else None
    tradeoffs: list[str] = []
    conditions: list[str] = []
    for item in ok_results:
        tradeoffs.extend(item.get("cons") or [])
        tradeoffs.extend(item.get("risks") or [])
        conditions.extend(item.get("open_questions") or [])
    rationale = (
        "Moderator synthesis unavailable; this is a deterministic summary of the individual expert recommendations."
        if lang == "en" else
        "Moderator-Synthese nicht verfügbar; dies ist eine deterministische Zusammenfassung der einzelnen Expertenempfehlungen."
    )
    return {
        "recommended_option": original or (best.title() if best else ("offen" if lang == "de" else "undecided")),
        "confidence": confidence,
        "rationale": rationale,
        "tradeoffs": list(dict.fromkeys(tradeoffs))[:4],
        "conditions": list(dict.fromkeys(conditions))[:4],
        "next_steps": [
            "Clarify the open questions before committing." if lang == "en"
            else "Offene Fragen vor der Umsetzung klären."
        ],
    }


def _run_synthesis(
    question: str,
    options: list[str],
    context: str,
    results: list[dict[str, Any]],
    lang: str,
    timeout: int,
) -> tuple[dict[str, Any], str]:
    system, user = _synthesis_prompt(question, options, context, results, lang)
    ok, text, source = _call_llm(system, user, timeout)
    data = _parse_json_object(text) if ok else None
    if isinstance(data, dict):
        return {
            "recommended_option": _clip(data.get("recommended_option"), 120),
            "confidence": _as_float(data.get("confidence")),
            "rationale": _clip(data.get("rationale"), 480),
            "tradeoffs": _normalize_list(data.get("tradeoffs"))[:4],
            "conditions": _normalize_list(data.get("conditions"))[:4],
            "next_steps": _normalize_list(data.get("next_steps"))[:4],
        }, source
    return _fallback_synthesis(results, lang), "fallback"


def _format_output(
    question: str,
    options: list[str],
    roles: list[str],
    results: list[dict[str, Any]],
    synthesis: dict[str, Any],
    synthesis_source: str,
    lang: str,
    elapsed_ms: int,
) -> str:
    answered = sum(1 for r in results if r.get("ok"))
    en = lang == "en"
    lines = [
        "DECISION COUNCIL SYNTHESIS" if en else "DECISION-COUNCIL-SYNTHESE",
        f"Question: {_clip(question, 240)}" if en else f"Frage: {_clip(question, 240)}",
    ]
    if options:
        label = "Options" if en else "Optionen"
        lines.append(f"{label}: {_clip(' | '.join(options), 300)}")
    lines.append(
        f"Recommended option: {synthesis.get('recommended_option') or ('undecided' if en else 'offen')}"
        if en else
        f"Empfohlene Option: {synthesis.get('recommended_option') or 'offen'}"
    )
    confidence = synthesis.get("confidence")
    if confidence is not None:
        lines.append(f"Confidence: {confidence:.2f}" if en else f"Konfidenz: {confidence:.2f}")
    if synthesis.get("rationale"):
        lines.append(f"Rationale: {_clip(synthesis['rationale'], 420)}" if en
                     else f"Begründung: {_clip(synthesis['rationale'], 420)}")
    tradeoffs = _short_list(synthesis.get("tradeoffs"), limit=3, item_chars=74)
    if tradeoffs:
        lines.append(f"Trade-offs: {tradeoffs}" if en else f"Abwägungen: {tradeoffs}")
    conditions = _short_list(synthesis.get("conditions"), limit=3, item_chars=74)
    if conditions:
        lines.append(f"Conditions: {conditions}" if en else f"Bedingungen: {conditions}")
    next_steps = _short_list(synthesis.get("next_steps"), limit=2, item_chars=74)
    if next_steps:
        lines.append(f"Next steps: {next_steps}" if en else f"Nächste Schritte: {next_steps}")
    lines.append("")
    lines.append(
        f"EXPERT SNAPSHOTS ({answered}/{len(roles)} answered, real LLM calls; synthesis={synthesis_source}, "
        f"{elapsed_ms} ms)"
        if en else
        f"EXPERTEN-SNAPSHOTS ({answered}/{len(roles)} beantwortet, echte LLM-Aufrufe; Synthese={synthesis_source}, "
        f"{elapsed_ms} ms)"
    )
    for item in results:
        role = item.get("role", "?")
        if not item.get("ok"):
            lines.append(f"- {role}: FAILED — {_clip(item.get('error'), 140)}")
            continue
        recommend = _clip(item.get("recommended_option"), 80) or "—"
        confidence = item.get("confidence")
        conf_txt = f", conf {confidence:.2f}" if isinstance(confidence, (int, float)) else ""
        header = f"- {role} [{item.get('provider', '?')}] → {recommend} ({item.get('stance', '?')}{conf_txt})"
        parts = [header]
        if item.get("summary"):
            parts.append(f"Summary: {_clip(item['summary'], 180)}" if en else f"Kurz: {_clip(item['summary'], 180)}")
        pros = _short_list(item.get("pros"), limit=2, item_chars=64)
        if pros:
            parts.append(f"Pro: {pros}")
        cons = _short_list((item.get("cons") or []) + (item.get("risks") or []), limit=2, item_chars=64)
        if cons:
            parts.append(f"Contra/Risk: {cons}" if en else f"Contra/Risiko: {cons}")
        opens = _short_list(item.get("open_questions"), limit=1, item_chars=64)
        if opens:
            parts.append(f"Open: {opens}" if en else f"Offen: {opens}")
        lines.append(" | ".join(parts))
    return "\n".join(lines).strip()[:4200]


def decision_council(parameters: dict, player=None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    question = str(params.get("question") or "").strip()
    if not question:
        return "Keine Entscheidungsfrage angegeben." if _normalize_language(params.get("language")) == "de" else "No decision question provided."
    lang = _normalize_language(params.get("language") or params.get("lang"), question)
    roles = _normalize_roles(params.get("experts") or params.get("roles"), lang)
    if not roles:
        supported = ", ".join(EXPERT_ROLES)
        return (
            f"Unbekannte Expertenrolle. Verfügbar: {supported}."
            if lang == "de" else f"Unknown expert role. Available: {supported}."
        )
    options = _normalize_list(params.get("options"))[:6]
    context = _clip(params.get("context"), 2200)
    try:
        raw_timeout = int(params.get("timeout") or _DEFAULT_TIMEOUT)
    except (TypeError, ValueError):
        raw_timeout = _DEFAULT_TIMEOUT
    timeout = max(15, min(120, raw_timeout))
    project_context = _read_project_context(lang)

    started = time.monotonic()
    workers = min(len(roles), MAX_EXPERTS)
    with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="council") as pool:
        futures = [
            pool.submit(
                _run_expert, role, question, options, context, project_context, lang, timeout
            )
            for role in roles
        ]
        results = []
        for future in futures:
            try:
                results.append(future.result())
            except Exception as exc:
                results.append({
                    "role": "unknown",
                    "role_name": "unknown",
                    "ok": False,
                    "provider": "none",
                    "error": f"{type(exc).__name__}: {exc}",
                })

    ok_results = [r for r in results if r.get("ok")]
    if not ok_results:
        errs = "; ".join(f"{r.get('role')}: {_clip(r.get('error'), 120)}" for r in results[:3])
        elapsed_ms = round((time.monotonic() - started) * 1000)
        return (
            f"Decision Council failed: no expert LLM answered ({elapsed_ms} ms). {errs}"
            if lang == "en" else
            f"Decision Council fehlgeschlagen: kein Experten-LLM hat geantwortet ({elapsed_ms} ms). {errs}"
        )

    synthesis, synthesis_source = _run_synthesis(
        question, options, context, results, lang, timeout
    )
    elapsed_ms = round((time.monotonic() - started) * 1000)
    output = _format_output(
        question, options, roles, results, synthesis, synthesis_source, lang, elapsed_ms
    )
    if player:
        try:
            player.write_log(
                f"SYS: Decision Council — {len(ok_results)}/{len(roles)} Experten, "
                f"Empfehlung: {_clip(synthesis.get('recommended_option'), 80)}"
            )
        except Exception:
            pass
    return output


TOOL = {
    "name": "decision_council",
    "description": (
        "Real parallel expert council for design, architecture and 'what/how should we decide' "
        "questions. Consults distinct expert roles (architecture, UX, security, delivery, QA) "
        "with real LLM calls plus project knowledge, and returns structured pros/cons/risks, "
        "open questions and a moderator recommendation. Use this before implementing a "
        "consequential technical or product decision."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "question": {
                "type": "STRING",
                "description": "The decision question, including constraints and goal.",
            },
            "options": {
                "type": "ARRAY",
                "items": {"type": "STRING"},
                "description": "Optional candidate options to compare.",
            },
            "context": {
                "type": "STRING",
                "description": "Optional extra constraints, current state or preferences.",
            },
            "experts": {
                "type": "ARRAY",
                "items": {"type": "STRING"},
                "description": "Optional roles: architecture, ux, security, delivery, qa (default: first four).",
            },
            "language": {
                "type": "STRING",
                "description": "Optional response language: de or en (auto-detected from the question).",
            },
        },
        "required": ["question"],
    },
    "handler": decision_council,
}
