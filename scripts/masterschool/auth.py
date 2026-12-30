"""
Masterschool Auth — Playwright-Login mit Session-Persistenz.

Strategie:
  1. storage_state.json vorhanden & frisch (<7 Tage) → direkt verwenden
  2. Sonst: Browser öffnen, Login manuell durchführen (oder Auto-Login
     mit MASTERSCHOOL_EMAIL/PASSWORD aus .env), storage_state speichern

Aufruf:
  .venv/bin/python -m scripts.masterschool.auth          # Session sicherstellen
  .venv/bin/python -m scripts.masterschool.auth --check  # Nur Status prüfen
"""
import asyncio
import json
import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
load_dotenv(PROJECT_ROOT / ".env")

from masterschool_vision_debug import read_playwright_state, safe_url, wait_for_playwright_state

BASE_URL = "https://app.masterschool.com"
LOGIN_URL = f"{BASE_URL}/campus/auth/login"
STATE_PATH = PROJECT_ROOT / "data" / "masterschool_storage_state.json"
STATE_MAX_AGE_DAYS = 7


def state_is_fresh() -> bool:
    if not STATE_PATH.exists():
        return False
    age = datetime.now() - datetime.fromtimestamp(STATE_PATH.stat().st_mtime)
    return age < timedelta(days=STATE_MAX_AGE_DAYS)


async def _try_auto_login(page) -> str:
    """
    Startet den Login. Masterschool nutzt Magic-Link (E-Mail).
    Gibt zurück: 'magic_link_sent' | 'logged_in' | 'failed'
    """
    email = os.environ.get("MASTERSCHOOL_EMAIL", "")
    if not email:
        return "failed"

    try:
        # Falls "Login with email"-Button sichtbar: klicken und auf Zustandswechsel warten
        btn = page.locator('button:has-text("Login with email"), a:has-text("Login with email")')
        if await btn.count() > 0 and await btn.first.is_visible():
            before_click = await read_playwright_state(page)
            await btn.first.click()
            await wait_for_playwright_state(
                page, timeout=2.5, poll=0.15, require_change_from=before_click
            )

        # E-Mail-Feld (type=text) füllen + Enter und auf Reaktion warten
        email_input = page.locator('input[type="email"], input[type="text"], input[name="email"]').first
        if await email_input.count() == 0:
            return "failed"
        before_submit = await read_playwright_state(page)
        await email_input.fill(email)
        await email_input.press("Enter")
        state = await wait_for_playwright_state(
            page, timeout=6.0, poll=0.2, require_change_from=before_submit
        )
        url = page.url.lower()
        page_state = state.get("state")
        print(f"   🔎 Login-Seite: {page_state} | {', '.join(state.get('evidence') or []) or 'keine'}")
        if page_state == "email_verification" or "verify-email" in url or "verify" in url:
            return "magic_link_sent"
        if page_state in ("dashboard", "course", "quiz") or ("auth" not in url and "login" not in url):
            return "logged_in"
        return "failed"
    except Exception as e:
        print(f"   ⚠️ Auto-Login fehlgeschlagen: {e}")
        return "failed"


async def _launch(p, headless: bool):
    """Startet Browser: System-Chrome bevorzugt (kein Download nötig)."""
    try:
        return await p.chromium.launch(headless=headless, channel="chrome")
    except Exception:
        return await p.chromium.launch(headless=headless)


async def ensure_session(headless: bool = False) -> dict:
    """
    Stellt eine gültige Masterschool-Session sicher.
    Gibt storage_state dict zurück (oder leer bei Misserfolg).
    """
    from playwright.async_api import async_playwright

    if state_is_fresh():
        print(f"✅ Session-State frisch ({STATE_PATH.name}, <{STATE_MAX_AGE_DAYS} Tage)")
        return json.loads(STATE_PATH.read_text())

    print("🔐 Masterschool-Login wird durchgeführt ...")
    async with async_playwright() as p:
        browser = await _launch(p, headless)
        context = await browser.new_context(viewport={"width": 1280, "height": 800})
        page = await context.new_page()

        await page.goto(LOGIN_URL, wait_until="domcontentloaded", timeout=60000)
        await wait_for_playwright_state(page, timeout=8.0, poll=0.2)

        login_result = await _try_auto_login(page)
        if login_result == "magic_link_sent":
            print("   📧 Magic-Link an E-Mail gesendet!")
            print("   👉 Bitte den Link in der E-Mail anklicken (Browser bleibt offen).")
            print("   ⏳ Warten auf Login (max. 5 Min) ...")
        elif login_result == "logged_in":
            print("   ✅ Direkt eingeloggt")
        else:
            print("   ℹ️ Auto-Login nicht möglich → manueller Login im Browser")
            print("   👉 Bitte im Browser einloggen. Warten auf Dashboard ...")

        # Warten bis Login erkennbar: URL verlässt /auth|login|verify
        try:
            await page.wait_for_url(
                lambda url: all(k not in url.lower() for k in ("auth", "login", "verify")),
                timeout=300000,
            )
        except Exception:
            print("   ❌ Timeout beim Login")
            await browser.close()
            return {}

        # Auf stabilen Campus-Zustand warten (statt fester Wartezeit)
        settled = await wait_for_playwright_state(page, timeout=6.0, poll=0.2)
        print(f"   🔎 Campus-Zustand: {settled.get('state')} | {', '.join(settled.get('evidence') or []) or 'keine'}")
        state = await context.storage_state()
        STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
        STATE_PATH.write_text(json.dumps(state, indent=2))
        print(f"✅ Session gespeichert: {STATE_PATH}")
        await browser.close()
        return state


async def check_session() -> bool:
    """Prüft ob die gespeicherte Session noch gültig ist."""
    if not state_is_fresh():
        print("❌ Kein frischer Session-State vorhanden")
        return False
    from playwright.async_api import async_playwright

    state = json.loads(STATE_PATH.read_text())
    async with async_playwright() as p:
        browser = await _launch(p, True)
        context = await browser.new_context(storage_state=state)
        page = await context.new_page()
        try:
            await page.goto(f"{BASE_URL}/campus", wait_until="domcontentloaded", timeout=30000)
            state = await wait_for_playwright_state(page, timeout=8.0, poll=0.2)
            page_state = state.get("state")
            ok = page_state not in ("login_required", "email_verification", "error", "loading")
            evidence = ", ".join(state.get("evidence") or []) or "keine"
            print(("✅" if ok else "❌") + f" Session-Check ({page_state}): {state.get('url') or safe_url(page.url)} | {evidence}")
            await browser.close()
            return ok
        except Exception as e:
            print(f"❌ Session-Check fehlgeschlagen: {e}")
            await browser.close()
            return False


if __name__ == "__main__":
    if "--check" in sys.argv:
        ok = asyncio.run(check_session())
        sys.exit(0 if ok else 1)
    state = asyncio.run(ensure_session(headless=False))
    sys.exit(0 if state else 1)
