#!/usr/bin/env python3
"""Deterministic visual diagnostics and page-state detection for Masterschool.

Combines local image understanding (operator_ultron/core/vision.py: Apple
Vision when available, otherwise Tesseract/Pillow) with URL/title/DOM text to
classify page states and to poll browser readiness without fixed sleeps.
"""

from __future__ import annotations

import argparse
import asyncio
import importlib.util
import json
import os
import re
import time
from pathlib import Path
from typing import Any, Callable, Dict, Optional

_VISION_MODULE = None
_VISION_LOADED = False
_JWT_RE = re.compile(r"eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+")
_LOGIN_PROXY_RE = re.compile(r"(/login-proxy/)[^/?#\s]+")
_MAX_TEXT = 4000
_MAX_OCR_EXCERPT = 1200

_STATE_PRIORITY = [
    "error",
    "email_verification",
    "login_required",
    "quiz",
    "course",
    "dashboard",
    "loading",
]

_STATE_KEYWORDS = {
    "error": [
        "access denied", "forbidden", "not found", "internal server error",
        "something went wrong", "session expired", "token expired",
        "invalid token", "unauthorized", "zugriff verweigert", "fehler",
        "error 403", "error 404", "error 500", "404", "403",
    ],
    "email_verification": [
        "verify your email", "verify email", "verification email",
        "verification code", "check your email", "confirm your email",
        "email verification", "bestätige deine e-mail", "bestätigungsmail",
        "verifizierung", "verification link",
    ],
    "login_required": [
        "sign in", "log in", "login", "anmelden", "email address",
        "password", "passwort", "forgot password", "continue with email",
        "create account", "registrieren", "login-proxy",
    ],
    "quiz": [
        "quiz", "question 1", "question 2", "submit answer", "multiple choice",
        "assessment", "prüfung", "quizfrage", "select the correct answer",
        "choose the correct answer", "your answer",
    ],
    "course": [
        "lesson", "unit", "module", "learning journey", "lernpfad",
        "kurs", "lektion", "course content", "curriculum", "chapter",
        "video lesson", "mark as complete", "next lesson",
    ],
    "dashboard": [
        "dashboard", "my courses", "meine kurse", "continue learning",
        "program", "calendar", "kalender", "welcome back", "campus",
        "learning path", "start learning",
    ],
    "loading": [
        "loading", "please wait", "bitte warten", "wird geladen", "loading...",
    ],
}

_URL_PATTERNS = {
    "error": [r"/(403|404|500)(?:/|$)", r"/error(?:/|$)", r"/access-denied"],
    "email_verification": [r"/verify(?:/|$)", r"/verification(?:/|$)", r"/confirm-email"],
    "login_required": [r"/login(?:/|$)", r"/login-proxy(?:/|$)", r"/signin(?:/|$)", r"/auth(?:/|$)"],
    "quiz": [r"/quiz(?:/|$)", r"/assessment(?:/|$)", r"/exam(?:/|$)"],
    "course": [r"/(course|courses|lesson|lessons|unit|units|module|modules)(?:/|$)", r"/learn(?:/|$)"],
    "dashboard": [r"/campus(?:/|$)", r"/dashboard(?:/|$)", r"/home(?:/|$)", r"/program(?:/|$)"],
}


def sanitize_url(url: Optional[str]) -> str:
    """Mask login-proxy tokens and JWTs before printing or storing URLs."""
    if not url:
        return ""
    text = _JWT_RE.sub("<redacted>", str(url))
    return _LOGIN_PROXY_RE.sub(r"\1<redacted>", text)


safe_url = sanitize_url


def _load_vision():
    global _VISION_MODULE, _VISION_LOADED
    if _VISION_LOADED:
        return _VISION_MODULE
    _VISION_LOADED = True
    path = Path(__file__).resolve().parent / "operator_ultron" / "core" / "vision.py"
    if not path.exists():
        return None
    try:
        spec = importlib.util.spec_from_file_location("_ultron_vision", path)
        if spec is None or spec.loader is None:
            return None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _VISION_MODULE = module
    except Exception:
        _VISION_MODULE = None
    return _VISION_MODULE


def image_facts(path: str | Path) -> Dict[str, Any]:
    """Return normalized local vision facts for an image file."""
    img_path = Path(str(path)).expanduser()
    if not img_path.exists() or not img_path.is_file():
        return {"error": f"Datei nicht gefunden: {img_path}"}
    vision = _load_vision()
    if vision is None:
        return {"error": "Lokales Vision-Modul nicht verfügbar"}
    try:
        if getattr(vision, "_is_dataless", lambda _p: False)(img_path):
            return {"error": vision.analyze_image(img_path, action="describe")}
        facts = vision._vision_facts(img_path)
    except Exception as exc:
        try:
            message = vision.analyze_image(img_path, action="describe")
        except Exception:
            message = f"Bildanalyse fehlgeschlagen: {type(exc).__name__}: {exc}"
        return {"error": message}
    ocr = str(facts.get("ocr") or "").strip()
    return {
        "path": str(img_path),
        "meta": facts.get("meta") or {},
        "ocr_text": ocr,
        "ocr_excerpt": ocr[:_MAX_OCR_EXCERPT],
        "labels": facts.get("labels") or [],
        "faces": int(facts.get("faces") or 0),
        "colors": facts.get("colors") or [],
        "style": facts.get("style") or {},
        "layout": facts.get("layout") or {},
        "engines": facts.get("engines") or [],
    }


def _score_state(state: str, url_low: str, title_low: str, text_sources: list[tuple[str, str]]) -> tuple[float, list[str]]:
    score = 0.0
    evidence: list[str] = []
    for pattern in _URL_PATTERNS.get(state, []):
        if re.search(pattern, url_low):
            score += 5.0
            evidence.append(f"url:{pattern}")
            break
    for keyword in _STATE_KEYWORDS.get(state, []):
        if keyword in title_low:
            score += 3.0
            evidence.append(f"title:{keyword}")
        hit = False
        for source, text in text_sources:
            if keyword in text:
                weight = 2.0 if source == "text" else 1.5
                score += weight
                evidence.append(f"{source}:{keyword}")
                hit = True
                break
        if hit and score >= 9.0:
            break
    return score, evidence


def classify_page_state(
    *,
    url: str = "",
    title: str = "",
    text: str = "",
    ocr_text: str = "",
) -> Dict[str, Any]:
    """Classify a Masterschool page from URL/title/DOM text/OCR without an LLM."""
    url_low = (url or "").lower()
    title_low = (title or "").lower()
    sources: list[tuple[str, str]] = []
    if text:
        sources.append(("text", text.lower()))
    if ocr_text:
        sources.append(("ocr", ocr_text.lower()))
    short_text = bool((text or ocr_text).strip()) and len((text or ocr_text).strip()) < 400
    scores: Dict[str, float] = {}
    evidence_by_state: Dict[str, list[str]] = {}
    for state in _STATE_PRIORITY:
        score, evidence = _score_state(state, url_low, title_low, sources)
        if state == "loading" and not short_text and not any(
            p in url_low for p in ("loading", "spinner")
        ):
            score *= 0.25
            evidence = evidence[:1]
        if state == "dashboard" and "login-proxy" in url_low:
            score = 0.0
            evidence = []
        scores[state] = score
        evidence_by_state[state] = evidence

    loading_text_hit = short_text and any(
        e.startswith(("text:", "ocr:")) for e in evidence_by_state.get("loading", [])
    )
    if loading_text_hit:
        for other in ("dashboard", "course", "quiz", "login_required", "email_verification"):
            if not any(e.startswith(("text:", "ocr:")) for e in evidence_by_state.get(other, [])):
                scores[other] = 0.0
                evidence_by_state[other] = []

    best_state = "unknown"
    best_score = 0.0
    for state in _STATE_PRIORITY:
        if scores[state] > best_score:
            best_score = scores[state]
            best_state = state
    if best_score < 1.5:
        best_state = "unknown"
        confidence = 0.0 if not (url_low or title_low or sources) else 0.2
        evidence = []
    else:
        confidence = round(min(0.99, 0.45 + best_score / 16.0), 2)
        evidence = evidence_by_state.get(best_state, [])[:6]
    return {
        "state": best_state,
        "confidence": confidence,
        "evidence": evidence,
        "scores": {k: round(v, 2) for k, v in scores.items() if v > 0},
    }


def diagnose_page(
    *,
    url: str = "",
    title: str = "",
    text: str = "",
    screenshot: Optional[str | Path] = None,
    ocr_text: str = "",
) -> Dict[str, Any]:
    """Combine optional screenshot analysis with page metadata into one report."""
    started = time.monotonic()
    image: Dict[str, Any] = {}
    ocr = ocr_text or ""
    if screenshot:
        image = image_facts(screenshot)
        if not ocr:
            ocr = str(image.get("ocr_text") or "")
    result = classify_page_state(url=safe_url(url), title=title, text=text, ocr_text=ocr)
    result.update({
        "url": sanitize_url(url),
        "title": title,
        "elapsed_ms": round((time.monotonic() - started) * 1000),
    })
    if screenshot:
        result["screenshot"] = str(screenshot)
        result["image"] = image
    return result


def read_browser_state(driver: Any) -> Dict[str, str]:
    """Read URL, title, body text and readyState from a Selenium-like driver."""
    raw_url = ""
    title = ""
    text = ""
    ready = ""
    try:
        raw_url = str(getattr(driver, "current_url", "") or "")
    except Exception:
        pass
    try:
        title = str(getattr(driver, "title", "") or "")
    except Exception:
        pass
    try:
        data = driver.execute_script(
            "return {url: location.href, title: document.title, "
            "text: (document.body ? document.body.innerText : '').slice(0, 4000), "
            "ready: document.readyState};"
        )
        if isinstance(data, dict):
            raw_url = str(data.get("url") or raw_url)
            title = str(data.get("title") or title)
            text = str(data.get("text") or "")
            ready = str(data.get("ready") or "")
    except Exception:
        try:
            body = driver.find_element("tag name", "body")
            text = str(getattr(body, "text", "") or "")[:_MAX_TEXT]
        except Exception:
            pass
    return {
        "url": raw_url,
        "title": title,
        "text": text[:_MAX_TEXT],
        "ready": ready,
    }


def _is_ready_state(classified: Dict[str, Any], text: str, ready: str) -> bool:
    state = classified.get("state")
    if state in ("loading", "unknown"):
        return False
    if ready and ready != "complete":
        return False
    if state in ("login_required", "email_verification", "error"):
        return True
    return bool(text.strip()) or state in ("dashboard", "course", "quiz")


def wait_for_state(
    probe: Callable[[], Dict[str, str]],
    *,
    timeout: float = 8.0,
    poll: float = 0.2,
    require_change_from: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Poll a probe until a deterministic settled page state appears."""
    deadline = time.monotonic() + max(0.0, timeout)
    baseline_url = (require_change_from or {}).get("url", "")
    baseline_text = (require_change_from or {}).get("text", "")[:300]
    polls = 0
    last: Dict[str, Any] = {}
    while True:
        polls += 1
        snapshot = probe() or {}
        raw_url = str(snapshot.get("url") or "")
        text = str(snapshot.get("text") or "")
        ready = str(snapshot.get("ready") or "")
        classified = classify_page_state(
            url=sanitize_url(raw_url), title=str(snapshot.get("title") or ""), text=text
        )
        changed = True
        if require_change_from is not None:
            changed = (
                raw_url != baseline_url
                or text[:300] != baseline_text
                or classified["state"] != classify_page_state(
                    url=sanitize_url(baseline_url), text=baseline_text
                )["state"]
            )
        last = {
            **classified,
            "url": sanitize_url(raw_url),
            "title": str(snapshot.get("title") or ""),
            "ready_state": ready,
            "polls": polls,
            "timed_out": False,
            "changed": changed,
            "elapsed_ms": round((time.monotonic() - (deadline - max(0.0, timeout))) * 1000),
            "raw_text": text,
        }
        settled = _is_ready_state(classified, text, ready)
        if (settled and (require_change_from is None or changed)) or time.monotonic() >= deadline:
            last["timed_out"] = not (settled and (require_change_from is None or changed))
            return last
        time.sleep(min(poll, max(0.0, deadline - time.monotonic())))


def wait_for_browser_state(
    driver: Any,
    *,
    timeout: float = 8.0,
    poll: float = 0.2,
    require_change_from: Optional[Dict[str, str]] = None,
    screenshot_path: Optional[str | Path] = None,
    analyze_screenshot: bool = True,
) -> Dict[str, Any]:
    """Wait for a Selenium-like driver and optionally analyze the final screenshot."""
    result = wait_for_state(
        lambda: read_browser_state(driver),
        timeout=timeout,
        poll=poll,
        require_change_from=require_change_from,
    )
    raw_text = str(result.pop("raw_text", ""))
    if screenshot_path:
        try:
            driver.save_screenshot(str(screenshot_path))
        except Exception as exc:
            result["screenshot_error"] = str(exc)
        else:
            if analyze_screenshot:
                vision = diagnose_page(
                    url=result.get("url", ""),
                    title=result.get("title", ""),
                    text=raw_text,
                    screenshot=screenshot_path,
                )
                if (
                    (result.get("state") in ("unknown", "loading") or not raw_text.strip())
                    and vision.get("state") not in ("unknown", "loading")
                ):
                    result["state"] = vision["state"]
                    result["confidence"] = vision["confidence"]
                    result["evidence"] = vision["evidence"]
                result["vision"] = vision
            else:
                result["screenshot"] = str(screenshot_path)
    return result


async def read_playwright_state(page: Any) -> Dict[str, str]:
    """Read URL, title, body text and readyState from an async Playwright page."""
    raw_url = ""
    title = ""
    text = ""
    ready = ""
    try:
        raw_url = str(getattr(page, "url", "") or "")
    except Exception:
        pass
    try:
        title = str(await page.title() or "")
    except Exception:
        pass
    try:
        data = await page.evaluate(
            "() => ({url: location.href, title: document.title, "
            "text: (document.body ? document.body.innerText : '').slice(0, 4000), "
            "ready: document.readyState})"
        )
        if isinstance(data, dict):
            raw_url = str(data.get("url") or raw_url)
            title = str(data.get("title") or title)
            text = str(data.get("text") or "")
            ready = str(data.get("ready") or "")
    except Exception:
        pass
    return {
        "url": raw_url,
        "title": title,
        "text": text[:_MAX_TEXT],
        "ready": ready,
    }


async def wait_for_playwright_state(
    page: Any,
    *,
    timeout: float = 8.0,
    poll: float = 0.2,
    require_change_from: Optional[Dict[str, str]] = None,
    screenshot_path: Optional[str | Path] = None,
) -> Dict[str, Any]:
    """Async counterpart of wait_for_browser_state for Playwright pages."""
    started = time.monotonic()
    deadline = started + max(0.0, timeout)
    baseline_url = (require_change_from or {}).get("url", "")
    baseline_text = (require_change_from or {}).get("text", "")[:300]
    polls = 0
    last: Dict[str, Any] = {}
    while True:
        polls += 1
        snapshot = await read_playwright_state(page)
        raw_url = str(snapshot.get("url") or "")
        text = str(snapshot.get("text") or "")
        ready = str(snapshot.get("ready") or "")
        classified = classify_page_state(
            url=sanitize_url(raw_url), title=str(snapshot.get("title") or ""), text=text
        )
        changed = True
        if require_change_from is not None:
            changed = (
                raw_url != baseline_url
                or text[:300] != baseline_text
                or classified["state"] != classify_page_state(
                    url=sanitize_url(baseline_url), text=baseline_text
                )["state"]
            )
        settled = _is_ready_state(classified, text, ready)
        last = {
            **classified,
            "url": sanitize_url(raw_url),
            "title": str(snapshot.get("title") or ""),
            "ready_state": ready,
            "polls": polls,
            "timed_out": False,
            "changed": changed,
            "elapsed_ms": round((time.monotonic() - started) * 1000),
        }
        if (settled and (require_change_from is None or changed)) or time.monotonic() >= deadline:
            last["timed_out"] = not (settled and (require_change_from is None or changed))
            break
        await asyncio.sleep(min(poll, max(0.0, deadline - time.monotonic())))
    if screenshot_path:
        try:
            await page.screenshot(path=str(screenshot_path))
        except Exception as exc:
            last["screenshot_error"] = str(exc)
        else:
            vision = await asyncio.to_thread(
                diagnose_page,
                url=last.get("url", ""),
                title=last.get("title", ""),
                screenshot=screenshot_path,
            )
            if (
                last.get("state") in ("unknown", "loading")
                and vision.get("state") not in ("unknown", "loading")
            ):
                last["state"] = vision["state"]
                last["confidence"] = vision["confidence"]
                last["evidence"] = vision["evidence"]
            last["vision"] = vision
    return last


def resolve_masterschool_login_url(token_manager: Any = None) -> Optional[str]:
    """Resolve a login URL from env or a token manager; never from hardcoded data."""
    env_url = os.getenv("MASTERSCHOOL_LOGIN_URL", "").strip()
    if env_url:
        return env_url
    manager = token_manager
    if manager is None:
        try:
            from jwt_token_manager import get_token_manager
            manager = get_token_manager()
        except Exception:
            manager = None
    if manager is not None:
        try:
            url = manager.get_login_url()
            if url:
                return str(url)
        except Exception:
            pass
    return None


def _cli() -> int:
    parser = argparse.ArgumentParser(description="Lokale Masterschool-Bild-/Zustandsdiagnose")
    parser.add_argument("screenshot", nargs="?", help="Screenshot-Pfad")
    parser.add_argument("--url", default="")
    parser.add_argument("--title", default="")
    parser.add_argument("--text", default="")
    parser.add_argument("--json", action="store_true", help="JSON statt Kurztext")
    args = parser.parse_args()
    result = diagnose_page(
        url=args.url,
        title=args.title,
        text=args.text,
        screenshot=args.screenshot,
    )
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    print(f"Zustand: {result['state']} (Konfidenz {result['confidence']:.2f})")
    if result.get("evidence"):
        print("Belege: " + ", ".join(result["evidence"]))
    if result.get("url"):
        print(f"URL: {result['url']}")
    image = result.get("image") or {}
    if image.get("error"):
        print(f"Bildanalyse: {image['error']}")
    elif image:
        meta = image.get("meta") or {}
        dims = f"{meta.get('width')}×{meta.get('height')} px" if meta.get("width") else ""
        print(f"Bild: {meta.get('name', args.screenshot)} {dims}".strip())
        if image.get("engines"):
            print("Engines: " + ", ".join(image["engines"]))
        if image.get("ocr_excerpt"):
            print("OCR: " + image["ocr_excerpt"].replace("\n", " | ")[:400])
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli())
