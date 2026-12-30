"""
Masterschool Progress — strukturierter Fortschritt via API.

Nutzt den gespeicherten Session-State (auth.py) + accessToken aus
localStorage, um die Campus-API direkt abzufragen — kein UI-Scraping,
keine Screenshots nötig.

Aufruf:
  .venv/bin/python -m scripts.masterschool.progress          # Summary + JSON
  .venv/bin/python -m scripts.masterschool.progress --json   # nur JSON-Pfad
"""
import asyncio
import json
import sys
import time
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
PROGRESS_PATH = PROJECT_ROOT / "data" / "masterschool_progress.json"
BASE = "https://app.masterschool.com"


async def fetch_progress() -> dict:
    """Lädt Fortschritt + Programmstruktur via API. Gibt merged Dict zurück."""
    from playwright.async_api import async_playwright
    from scripts.masterschool.auth import _launch, STATE_PATH

    if not STATE_PATH.exists():
        raise RuntimeError("Kein Session-State — zuerst: python -m scripts.masterschool.auth")

    state = json.loads(STATE_PATH.read_text())
    async with async_playwright() as p:
        browser = await _launch(p, True)
        ctx = await browser.new_context(storage_state=state, viewport={"width": 1280, "height": 800})
        page = await ctx.new_page()
        await page.goto(f"{BASE}/campus", wait_until="domcontentloaded", timeout=60000)

        # Token aus localStorage (wird von der SPA nach Login gesetzt) — schnell pollen
        token = None
        deadline = time.monotonic() + 8.0
        while time.monotonic() < deadline:
            token = await page.evaluate("() => localStorage.getItem('accessToken')")
            if token:
                break
            await asyncio.sleep(0.2)
        if not token:
            await browser.close()
            raise RuntimeError("Kein accessToken im localStorage — Session ungültig, Login erneuern")

        async def api(path: str):
            return await page.evaluate(f"""async () => {{
                const r = await fetch('{BASE}{path}', {{
                    credentials: 'include',
                    headers: {{'Authorization': 'Bearer ' + localStorage.getItem('accessToken')}}
                }});
                return {{status: r.status, body: await r.text()}};
            }}""")

        prog = await api("/api/v1/campus/user/progress?language=English")
        program = await api("/api/v1/campus/program/?language=English")
        user = await api("/api/user")
        await browser.close()

    if prog["status"] != 200:
        raise RuntimeError(f"Progress-API {prog['status']}: {prog['body'][:200]}")

    return {
        "fetched_at": datetime.now().isoformat(timespec="seconds"),
        "user": json.loads(user["body"]) if user["status"] == 200 else {},
        "progress": json.loads(prog["body"]),
        "program": json.loads(program["body"]) if program["status"] == 200 else {},
    }


def summarize(data: dict) -> dict:
    """Erstellt eine kompakte Summary aus progress + program."""
    progress = data.get("progress") or {}
    program = data.get("program") or {}

    # Titel-Maps aus Programmstruktur
    unit_titles = {}
    sprint_titles = {}
    lesson_titles = {}
    for u in program.get("units", []):
        unit_titles[u.get("id")] = u.get("title") or f"Unit {u.get('shortId')}"
        for s in u.get("sprints", []):
            sprint_titles[s.get("id")] = s.get("title", "")
            for el in s.get("elements", []):
                lesson_titles[el.get("id")] = el.get("title", "")

    units_summary = []
    total_lessons = total_done = 0
    for u in progress.get("units", []):
        sprints_summary = []
        for s in u.get("sprints", []):
            lessons = s.get("lessons", [])
            done = sum(1 for l in lessons if l.get("isCompleted"))
            total_lessons += len(lessons)
            total_done += done
            sprints_summary.append({
                "id": s.get("id"),
                "title": sprint_titles.get(s.get("id"), ""),
                "completed": s.get("completed", False),
                "locked": s.get("locked", False),
                "lessons_total": len(lessons),
                "lessons_done": done,
            })
        units_summary.append({
            "id": u.get("id"),
            "shortId": u.get("shortId"),
            "title": unit_titles.get(u.get("id"), f"Unit {u.get('shortId')}"),
            "sprints": sprints_summary,
        })

    return {
        "fetched_at": data.get("fetched_at"),
        "program": program.get("shortTitle") or program.get("title") or "?",
        "overall": {
            "lessons_total": total_lessons,
            "lessons_done": total_done,
            "percent": round(100 * total_done / total_lessons, 1) if total_lessons else 0,
        },
        "units": units_summary,
    }


def print_summary(summary: dict) -> None:
    print(f"\n🎓 Masterschool Fortschritt — {summary['program']}")
    print(f"   Gesamt: {summary['overall']['lessons_done']}/{summary['overall']['lessons_total']} Lektionen "
          f"({summary['overall']['percent']}%)")
    print("")
    for u in summary["units"]:
        done = sum(s["lessons_done"] for s in u["sprints"])
        total = sum(s["lessons_total"] for s in u["sprints"])
        print(f"  📘 {u['title']} (SE{u.get('shortId')}) — {done}/{total}")
        for s in u["sprints"]:
            icon = "✅" if s["completed"] else ("🔒" if s["locked"] else "⬜")
            print(f"     {icon} {s['title'] or s['id'][-12:]} — {s['lessons_done']}/{s['lessons_total']}")
    print("")


async def main() -> None:
    data = await fetch_progress()
    summary = summarize(data)
    PROGRESS_PATH.parent.mkdir(parents=True, exist_ok=True)
    PROGRESS_PATH.write_text(json.dumps({"raw": data, "summary": summary}, indent=2, ensure_ascii=False))
    print_summary(summary)
    print(f"💾 Gespeichert: {PROGRESS_PATH}")


if __name__ == "__main__":
    if "--json" in sys.argv:
        data = asyncio.run(fetch_progress())
        print(json.dumps(summarize(data), indent=2, ensure_ascii=False))
    else:
        asyncio.run(main())
