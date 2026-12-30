"""Local-only visual audit tools for agents.

Wraps the deterministic page classifier and local vision facts from
``masterschool_vision_debug``/``operator_ultron/core/vision.py``. Screenshots
stay where the caller put them; nothing is copied, uploaded to Supabase or
written into a vector memory. Only text facts/evidence are returned to agents.
"""

from __future__ import annotations

import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

STORAGE_POLICY: Dict[str, str] = {
    "screenshots": "local-only (caller path, no copy)",
    "analysis_cache": "in-memory only (max 16 entries)",
    "supabase": "never written",
    "vector_memory": "never written",
}

_IMAGE_RE = re.compile(r"([^\s\"'<>]+\.(?:png|jpe?g|webp|bmp|tiff?))", re.IGNORECASE)
_METADATA_KEYS = ("screenshot_path", "screenshot", "image_path", "image")


def _resolve_path(value: str | Path) -> Path:
    path = Path(str(value)).expanduser()
    if path.is_absolute():
        return path
    cwd_path = Path.cwd() / path
    if cwd_path.exists():
        return cwd_path
    return PROJECT_ROOT / path


def find_screenshot_refs(text: str) -> List[Path]:
    """Extract existing image paths from free text (screenshot=..., paths)."""
    refs: List[Path] = []
    seen = set()
    for match in _IMAGE_RE.findall(text or ""):
        cleaned = match.strip(".,;:()[]{}")
        path = _resolve_path(cleaned)
        key = str(path.resolve()) if path.exists() else str(path)
        if key in seen:
            continue
        seen.add(key)
        if path.exists() and path.is_file():
            refs.append(path)
    return refs


def task_screenshot_path(task: Any) -> Optional[Path]:
    """Resolve an optional screenshot reference from task metadata/text."""
    metadata = getattr(task, "metadata", None)
    if isinstance(metadata, dict):
        for key in _METADATA_KEYS:
            value = metadata.get(key)
            if isinstance(value, (str, Path)) and str(value).strip():
                path = _resolve_path(str(value))
                if path.exists() and path.is_file():
                    return path
    text = f"{getattr(task, 'title', '')}\n{getattr(task, 'description', '')}"
    refs = find_screenshot_refs(text)
    return refs[0] if refs else None


def _summarize_facts(result: Dict[str, Any], image: Dict[str, Any]) -> Dict[str, Any]:
    style = image.get("style") or {}
    layout = image.get("layout") or {}
    return {
        "state": result.get("state"),
        "state_confidence": result.get("confidence"),
        "evidence": result.get("evidence") or [],
        "colors": image.get("colors") or [],
        "style": {
            "theme": style.get("theme"),
            "background": style.get("background"),
            "dark_share": style.get("dark_share"),
            "light_share": style.get("light_share"),
            "accents": style.get("accents") or [],
        },
        "layout": {
            "orientation": layout.get("orientation"),
            "columns": layout.get("columns"),
            "columns_label": layout.get("columns_label"),
            "align": layout.get("align"),
            "line_count": layout.get("line_count"),
            "bands": layout.get("bands") or [],
        },
        "ocr_excerpt": image.get("ocr_excerpt") or "",
        "meta": image.get("meta") or {},
        "engines": image.get("engines") or [],
        "image_error": image.get("error"),
    }


def audit_screenshot(
    screenshot: str | Path,
    *,
    url: str = "",
    title: str = "",
    text: str = "",
    expected_state: Optional[str] = None,
    lang: str = "de",
) -> Dict[str, Any]:
    """Audit one local screenshot and return deterministic agent-friendly facts."""
    started = time.monotonic()
    path = _resolve_path(screenshot)
    result: Dict[str, Any] = {
        "ok": False,
        "screenshot": str(path),
        "expected_state": expected_state,
        "state_matches": None,
        "storage": dict(STORAGE_POLICY),
        "persisted": False,
        "elapsed_ms": 0,
    }
    try:
        import masterschool_vision_debug as mvd
        diag = mvd.diagnose_page(url=url, title=title, text=text, screenshot=path)
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["elapsed_ms"] = round((time.monotonic() - started) * 1000)
        return result

    image = diag.get("image") or {}
    image_error = image.get("error")
    state = diag.get("state", "unknown")
    state_matches = None if expected_state is None else state == expected_state
    facts = _summarize_facts(diag, image)
    ok = not image_error and (state_matches is not False)
    result.update({
        "ok": ok,
        "state": state,
        "confidence": diag.get("confidence", 0),
        "evidence": diag.get("evidence") or [],
        "url": diag.get("url", ""),
        "title": diag.get("title", ""),
        "facts": facts,
        "summary": format_audit_for_prompt(
            {"state": state, "confidence": diag.get("confidence", 0),
             "evidence": diag.get("evidence") or [], "facts": facts},
            lang=lang,
        ),
        "state_matches": state_matches,
        "image_error": image_error,
        "elapsed_ms": round((time.monotonic() - started) * 1000),
    })
    if image_error:
        result["error"] = image_error
    return result


def ui_audit(screenshot: str | Path, **kwargs: Any) -> Dict[str, Any]:
    """Alias used by UI/UX agents."""
    return audit_screenshot(screenshot, **kwargs)


def vision_inspect(screenshot: str | Path, **kwargs: Any) -> Dict[str, Any]:
    """General-purpose alias for visual inspection."""
    return audit_screenshot(screenshot, **kwargs)


def audit_task_screenshot(task: Any, **kwargs: Any) -> Optional[Dict[str, Any]]:
    """Audit the screenshot referenced by a DevelopmentTask, if any."""
    path = task_screenshot_path(task)
    if not path:
        return None
    text = kwargs.pop("text", "") or f"{getattr(task, 'title', '')}\n{getattr(task, 'description', '')}"
    return audit_screenshot(path, text=text, **kwargs)


_EN_FACT_VALUES = {
    "dunkel": "dark",
    "hell": "light",
    "mittel": "medium",
    "einspaltig": "single-column",
    "mehrspaltig": "multi-column",
    "linksbündig": "left-aligned",
    "zentriert": "centered",
    "gemischt": "mixed",
    "Hochformat": "portrait",
    "Querformat": "landscape",
    "quadratisch": "square",
    "unbekannt": "unknown",
    "schwarz": "black",
    "weiß": "white",
    "grau": "gray",
    "dunkelgrau": "dark gray",
    "rot": "red",
    "orange": "orange",
    "braun": "brown",
    "gelb": "yellow",
    "grün": "green",
    "türkis": "turquoise",
    "blau": "blue",
    "blauviolett": "blue-violet",
    "violett": "violet",
    "pink": "pink",
    "farbig": "colorful",
}


def _norm_lang(lang: str) -> str:
    return "en" if str(lang or "").lower().startswith("en") else "de"


def _localize_value(value: Any, lang: str) -> Any:
    if lang != "en" or not isinstance(value, str):
        return value
    return _EN_FACT_VALUES.get(value, value)


def _localize_color_text(text: str, lang: str) -> str:
    if lang != "en":
        return text
    import re as _re
    return _re.sub(
        r"\(([^,()]+),",
        lambda m: f"({_EN_FACT_VALUES.get(m.group(1), m.group(1))},",
        text,
    )


def format_audit_for_prompt(audit: Dict[str, Any], *, lang: str = "de") -> str:
    """Render compact deterministic facts for an LLM prompt (DE/EN)."""
    en = _norm_lang(lang) == "en"
    if not audit:
        return "No visual audit available." if en else "Keine visuelle Prüfung verfügbar."
    if audit.get("error") and not audit.get("facts"):
        prefix = "Visual check failed: " if en else "Visuelle Prüfung fehlgeschlagen: "
        return prefix + str(audit["error"])
    facts = audit.get("facts") or {}
    style = facts.get("style") or {}
    layout = facts.get("layout") or {}
    state = audit.get("state", facts.get("state", "unknown"))
    confidence = audit.get("confidence", facts.get("state_confidence", 0))
    lines = [
        "Local visual audit (deterministic, no estimates):" if en
        else "Lokale visuelle Prüfung (deterministisch, keine Schätzungen):",
        (f"- State: {state} (confidence {confidence:.2f})" if en
         else f"- Zustand: {state} (Konfidenz {confidence:.2f})"),
    ]
    evidence = audit.get("evidence") or facts.get("evidence") or []
    if evidence:
        lines.append(("- Evidence: " if en else "- Belege: ") + ", ".join(evidence[:6]))
    colors = facts.get("colors") or []
    if colors:
        shown = ", ".join(_localize_color_text(c, _norm_lang(lang)) for c in colors[:5])
        lines.append(("- Dominant colors: " if en else "- Dominante Farben: ") + shown)
    bg = style.get("background") or {}
    if style:
        theme = _localize_value(style.get("theme", "?"), _norm_lang(lang))
        bg_name = _localize_value(bg.get("name", "?"), _norm_lang(lang))
        if en:
            lines.append(
                f"- Color style: {theme} (background {bg.get('hex', '?')}, {bg_name}; "
                f"{style.get('dark_share', 0)}% dark, {style.get('light_share', 0)}% light)"
            )
        else:
            lines.append(
                f"- Farbstil: {theme} (Hintergrund {bg.get('hex', '?')}, {bg_name}; "
                f"{style.get('dark_share', 0)}% dunkel, {style.get('light_share', 0)}% hell)"
            )
    accents = style.get("accents") or []
    if accents:
        rendered = ", ".join(
            f"{a.get('hex')} ({_localize_value(a.get('name', '?'), _norm_lang(lang))}, {a.get('share', 0)}%)"
            for a in accents[:3]
        )
        lines.append(("- Accent colors: " if en else "- Akzentfarben: ") + rendered)
    if layout:
        orientation = _localize_value(layout.get("orientation") or "?", _norm_lang(lang))
        columns = _localize_value(layout.get("columns_label") or "?", _norm_lang(lang))
        align = _localize_value(layout.get("align") or "?", _norm_lang(lang))
        if en:
            lines.append(
                f"- Layout: {orientation}, {columns}, text {align} "
                f"({layout.get('line_count', 0)} lines)"
            )
        else:
            lines.append(
                f"- Layout: {orientation}, {columns}, Text {align} "
                f"({layout.get('line_count', 0)} Zeilen)"
            )
        if layout.get("bands"):
            bands = [str(b) for b in layout["bands"][:3]]
            if en:
                bands = [
                    b.replace("oben:", "top:").replace("Mitte:", "middle:").replace("unten:", "bottom:")
                    for b in bands
                ]
            lines.append(("- Text bands: " if en else "- Textbereiche: ") + " | ".join(bands))
    ocr = facts.get("ocr_excerpt") or ""
    if ocr:
        lines.append(("- OCR excerpt: " if en else "- OCR-Auszug: ") + ocr.replace("\n", " | ")[:600])
    lines.append(
        "- Rule: Do not invent columns/UI elements/colors that are not present in these facts."
        if en else
        "- Regel: Keine Spalten/UI-Elemente/Farben erfinden, die nicht in diesen Fakten stehen."
    )
    lines.append(
        "- Storage: screenshot local only, no Supabase/vector write operation."
        if en else
        "- Speicherung: Screenshot nur lokal, keine Supabase-/Vektor-Schreiboperation."
    )
    return "\n".join(lines)


def smoke_check(
    screenshot: str | Path,
    *,
    expected_state: Optional[str] = None,
    url: str = "",
    title: str = "",
    text: str = "",
    lang: str = "de",
) -> Dict[str, Any]:
    """Run one visual smoke check for QA/fullstack agents."""
    result = audit_screenshot(
        screenshot,
        url=url,
        title=title,
        text=text,
        expected_state=expected_state,
        lang=lang,
    )
    result["smoke"] = True
    result["smoke_ok"] = bool(result.get("ok")) and (
        expected_state is None or result.get("state_matches") is True
    )
    return result


def task_visual_smoke(task: Any) -> Optional[Dict[str, Any]]:
    """Run the smoke check for a task's optional local screenshot."""
    path = task_screenshot_path(task)
    if not path:
        return None
    metadata = getattr(task, "metadata", None)
    expected_state = metadata.get("expected_state") if isinstance(metadata, dict) else None
    text = f"{getattr(task, 'title', '')}\n{getattr(task, 'description', '')}"
    return smoke_check(path, expected_state=expected_state, text=text)


def run_visual_smoke_tests(
    screenshots: Iterable[str | Path],
    *,
    expected_state: Optional[str] = None,
    url: str = "",
    title: str = "",
    text: str = "",
) -> Dict[str, Any]:
    """Run visual smoke checks for a list of local screenshots."""
    checks = [
        smoke_check(path, expected_state=expected_state, url=url, title=title, text=text)
        for path in screenshots
    ]
    return {
        "ok": bool(checks) and all(c.get("smoke_ok") for c in checks),
        "count": len(checks),
        "checks": checks,
        "storage": dict(STORAGE_POLICY),
        "persisted": False,
    }
