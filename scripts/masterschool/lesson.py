"""
Masterschool Lesson — Aufgaben verstehen & lösen.

Pipeline pro Lektion:
  1. Nächste unvollständige Lektion aus data/masterschool_progress.json finden
  2. Lektion-Seite öffnen → Aufgabenstellung + Exercise-IDs extrahieren
  3. Pro Exercise: Code via LLM generieren → Monaco setValue → Run → Review
  4. Ergebnis in data/masterschool_lessons.json speichern

Aufruf:
  .venv/bin/python -m scripts.masterschool.lesson --next          # nächste Lektion anzeigen
  .venv/bin/python -m scripts.masterschool.lesson --solve         # nächste Lektion lösen
  .venv/bin/python -m scripts.masterschool.lesson --solve --dry   # nur Code generieren, nicht einreichen
"""
import asyncio
import json
import re
import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
PROGRESS_PATH = PROJECT_ROOT / "data" / "masterschool_progress.json"
LESSONS_PATH = PROJECT_ROOT / "data" / "masterschool_lessons.json"
COMPLETED_PATH = PROJECT_ROOT / "data" / "masterschool_completed.json"
INSIGHTS_DIR = PROJECT_ROOT / "insights" / "masterschool"
BASE = "https://app.masterschool.com"
MAX_ATTEMPTS = 3


def load_completed() -> set:
    """Lädt URLs bereits abgeschlossener Lektionen (lokaler Cache)."""
    if COMPLETED_PATH.exists():
        try:
            return set(json.loads(COMPLETED_PATH.read_text()))
        except Exception:
            pass
    return set()


def mark_completed(url: str) -> None:
    done = load_completed()
    done.add(url)
    COMPLETED_PATH.write_text(json.dumps(sorted(done), indent=2))


# ---------------------------------------------------------------- Lektion finden

def find_next_lesson(skip_urls: set | None = None) -> dict:
    """Findet die nächste unvollständige Lektion mit providerUrl.

    skip_urls: Lektionen, die in dieser Session bereits verarbeitet wurden
    (verhindert Endlosschleifen, wenn ein Fortschritt nicht sofort sichtbar ist).
    Bereits lokal als abgeschlossen markierte URLs werden ebenfalls übersprungen.
    """
    skip_urls = set(skip_urls or set()) | load_completed()
    if not PROGRESS_PATH.exists():
        raise RuntimeError("Kein Fortschritt — zuerst: python -m scripts.masterschool.progress")
    data = json.loads(PROGRESS_PATH.read_text())
    for u in data["raw"]["progress"].get("units", []):
        for s in u.get("sprints", []):
            if s.get("locked"):
                continue
            for l in s.get("lessons", []):
                if not l.get("isCompleted") and l.get("progressPercentage", 0) < 1:
                    for t in l.get("tasksLoadedByUser", []):
                        url = t.get("providerUrl", "")
                        if url and url not in skip_urls:
                            return {
                                "element_id": l.get("elementId"),
                                "url": url,
                                "unit": u.get("shortId"),
                                "sprint": s.get("id", "")[-12:],
                                "progress": l.get("progressPercentage", 0),
                            }
    return None


# ---------------------------------------------------------------- LLM-Code-Generierung

async def generate_code(task_description: str, initial_code: str = "", feedback: str = "") -> str:
    """Generiert Python-Code für eine Masterschool-Aufgabe via UnifiedLLMClient."""
    from src.ai.unified_llm_client import UnifiedLLMClient

    client = UnifiedLLMClient(agent_type="coder")
    if not client.is_available():
        raise RuntimeError("LLM nicht verfügbar")

    system = (
        "Du bist ein Python-Experte für Masterschool-Kurse (Tech Foundations bis Fortgeschritten). "
        "Löse die Aufgabe präzise und idiomatisch. Antworte NUR mit dem Python-Code, "
        "ohne Markdown, ohne Erklärungen, ohne Tests. Der Code muss direkt lauffähig sein."
    )
    user = f"Aufgabe:\n{task_description}\n\n"
    if initial_code and initial_code.strip() not in ("", "# Your code here"):
        user += f"Vorhandener Code (ergänzen/verbessern):\n{initial_code}\n\n"
    if feedback:
        user += (
            f"Dein vorheriger Versuch wurde vom Reviewer abgelehnt. "
            f"Feedback:\n{feedback}\n\n"
            "Korrigiere den Code gezielt anhand des Feedbacks."
        )
    user += "\nGib nur den vollständigen Python-Code zurück."

    resp = await client.get_text_response(system, user)
    if not resp.get("success"):
        raise RuntimeError(f"LLM-Fehler: {resp.get('error', '?')}")
    code = resp.get("text", "") or resp.get("content", "")
    # Markdown-Codeblöcke entfernen
    code = re.sub(r"^```(?:python)?\s*", "", code.strip())
    code = re.sub(r"\s*```$", "", code)
    return code.strip() + "\n"


# ---------------------------------------------------------------- Browser-Automation

async def _api_get(page, path: str):
    return await page.evaluate("""async (url) => {
        const r = await fetch(url, {
            credentials: 'include',
            headers: {'Authorization': 'Bearer ' + localStorage.getItem('accessToken')}
        });
        return {status: r.status, body: await r.text()};
    }""", BASE + path)


async def get_lesson_details(page, lesson_url: str) -> dict:
    """Öffnet Lektion, extrahiert Aufgabenstellung + Exercise-IDs + Task-Status-Params."""
    # Task-Status-Params aus Netzwerk-Calls abfangen (taskId, notionPageId)
    # Eine Lektion hat MEHRERE Tasks → alle Calls sammeln, nicht nur den letzten
    task_status_calls: list[dict] = []

    def on_response(resp):
        if "lesson/task-status" in resp.url:
            from urllib.parse import urlparse, parse_qs
            qs = parse_qs(urlparse(resp.url).query)
            if "taskId" in qs:
                entry = {
                    "taskId": qs["taskId"][0],
                    "notionPageId": qs.get("notionPageId", [""])[0],
                }
                if entry not in task_status_calls:
                    task_status_calls.append(entry)

    page.on("response", on_response)
    await page.goto(lesson_url, wait_until="domcontentloaded", timeout=60000)
    await page.wait_for_timeout(5000)
    page.remove_listener("response", on_response)

    # Exercise-IDs aus iframes
    exercise_ids = []
    for f in await page.locator("iframe").all():
        src = await f.get_attribute("src") or ""
        m = re.search(r"/campus/exercise/([0-9a-f-]{36})", src)
        if m:
            exercise_ids.append(m.group(1))

    # Aufgabenstellung: Body-Text ohne Nav
    body = await page.locator("body").inner_text()
    # Ab "Previous subject" abschneiden
    body = body.split("Previous subject")[0]
    # Nav-Zeilen entfernen
    lines = [l.strip() for l in body.split("\n") if l.strip()]
    skip = {"Refer & Earn €500 🎁", "J"}
    text_lines = [l for l in lines if l not in skip and not l.startswith("http")]
    description = "\n".join(text_lines[:60])

    return {
        "exercise_ids": exercise_ids,
        "description": description,
        "url": lesson_url,
        "task_status_calls": task_status_calls,
        # Rückwärtskompatibilität: erster Call als "params"
        "task_status_params": task_status_calls[0] if task_status_calls else {},
    }


async def _task_status_data(page, params: dict) -> dict | None:
    """Ruft task-status API auf, gibt geparstes JSON oder None zurück."""
    if not params.get("taskId"):
        return None
    path = (f"/api/v1/campus/lesson/task-status?taskId={params['taskId']}"
            f"&notionPageId={params.get('notionPageId', '')}")
    res = await _api_get(page, path)
    if res["status"] != 200:
        return None
    try:
        return json.loads(res["body"])
    except Exception:
        return None


async def get_exercise_status(page, details: dict, exercise_id: str) -> str | None:
    """Ground Truth: Status eines Exercises via task-status API ('passed' o.ä.).

    Iteriert über ALLE erfassten task-status Calls der Lektion, bis einer
    das Exercise enthält (Lektion = mehrere Tasks, Exercises gehören zu einem).
    """
    for params in details.get("task_status_calls", []):
        data = await _task_status_data(page, params)
        if not data:
            continue
        status = (data.get("exercises") or {}).get(exercise_id)
        if status is not None:
            return status
    return None


async def verify_lesson(page, details: dict) -> dict:
    """Prüft den echten Abschluss-Status via task-status API (Ground Truth).

    Aggregiert über alle Tasks der Lektion: isCompleted = alle Tasks completed,
    exercises = Vereinigung aller Exercise-Status.
    """
    calls = details.get("task_status_calls", [])
    if not calls:
        return {"verified": False, "reason": "keine task-status Params erfasst"}
    all_exercises: dict = {}
    all_completed = True
    any_data = False
    for params in calls:
        data = await _task_status_data(page, params)
        if not data:
            continue
        any_data = True
        if not data.get("isCompleted", False):
            all_completed = False
        for k, v in (data.get("exercises") or {}).items():
            # 'passed' hat Vorrang vor 'not submitted'
            if all_exercises.get(k) != "passed":
                all_exercises[k] = v
    if not any_data:
        return {"verified": False, "reason": "task-status API lieferte keine Daten"}
    passed = sum(1 for v in all_exercises.values() if v == "passed")
    return {
        "verified": True,
        "isCompleted": all_completed,
        "exercises_total": len(all_exercises),
        "exercises_passed": passed,
        "exercise_statuses": all_exercises,
        "tasks_checked": len(calls),
    }


async def solve_exercise(page, exercise_id: str, code: str, dry_run: bool = False) -> dict:
    """Öffnet Exercise, setzt Code, Run + Review. Gibt Ergebnis zurück."""
    await page.goto(f"{BASE}/campus/exercise/{exercise_id}", wait_until="domcontentloaded", timeout=60000)
    await page.wait_for_timeout(5000)

    # Initial-Code holen (für Kontext)
    ex = await _api_get(page, f"/api/v1/campus/exercises/code/find/{exercise_id}")
    initial_code = ""
    if ex["status"] == 200:
        try:
            initial_code = json.loads(ex["body"]).get("exercise", {}).get("initialCode", "")
        except Exception:
            pass

    if dry_run:
        return {"exercise_id": exercise_id, "initial_code": initial_code, "generated_code": code, "dry_run": True}

    # Code via Monaco-API setzen
    set_result = await page.evaluate("""(code) => {
        try {
            if (window.monaco && monaco.editor) {
                const models = monaco.editor.getModels();
                if (models.length) { models[0].setValue(code); return 'ok'; }
            }
            return 'no-api';
        } catch(e) { return 'err:' + e.message; }
    }""", code)
    if set_result != "ok":
        return {"exercise_id": exercise_id, "error": f"Monaco-SetValue fehlgeschlagen: {set_result}"}
    await page.wait_for_timeout(1000)

    # Run
    run_btn = page.locator("button:has-text('Run')").first
    if await run_btn.count() == 0:
        return {"exercise_id": exercise_id, "error": "Kein Run-Button"}
    await run_btn.click()
    # Warten bis Output erscheint (Run ist clientseitig, Pyodide) — verhindert
    # dass Review zu früh klickt und "no code submitted" liefert
    for _ in range(10):
        await page.wait_for_timeout(2000)
        body_check = await page.locator("body").inner_text()
        idx_check = body_check.find("Output")
        if idx_check >= 0 and len(body_check[idx_check:idx_check + 80].strip()) > 10:
            break

    # Output lesen
    body = await page.locator("body").inner_text()
    output = ""
    idx = body.find("Output")
    if idx >= 0:
        output = body[idx:idx + 600]

    # Review (nur wenn Run erfolgreich)
    review_result = ""
    review_btn = page.locator("button:has-text('Review')").first
    if await review_btn.count() > 0:
        await review_btn.click()
        # Review kann asynchron sein ("Reviewing your submission...") — länger warten
        for _ in range(6):
            await page.wait_for_timeout(3000)
            body2 = await page.locator("body").inner_text()
            if "Reviewing your submission" not in body2:
                break
        # Feedback extrahieren: Marker suchen, sonst Text nach "Output"
        for marker in ["Have another look", "Congratulations", "Well done", "Great job", "Reviewing"]:
            i = body2.find(marker)
            if i >= 0:
                review_result = body2[i:i + 1500]
                break
        if not review_result:
            # Fallback: Text nach dem Output-Bereich (Reviewer-Feedback steht dort)
            idx_out = body2.rfind("Output")
            if idx_out >= 0:
                review_result = body2[idx_out:idx_out + 1500]
        if not review_result:
            review_result = body2[:400]

    # Erfolg erkennen: "Have another look" = abgelehnt, Glückwunsch-Marker = bestanden
    review_lower = review_result.lower()
    success = any(m in review_lower for m in ("congratulations", "well done", "great job", "passed")) \
        and "have another look" not in review_lower

    return {
        "exercise_id": exercise_id,
        "set_value": set_result,
        "output": output[:400],
        "review": review_result[:1500],
        "success": success,
    }


# ---------------------------------------------------------------- Hauptablauf

async def solve_next_lesson(dry_run: bool = False, lesson: dict | None = None) -> dict:
    from playwright.async_api import async_playwright
    from scripts.masterschool.auth import _launch, STATE_PATH

    if lesson is None:
        lesson = find_next_lesson()
    if not lesson:
        return {"error": "Keine unvollständige Lektion gefunden"}
    print(f"📖 Nächste Lektion: {lesson['url']}")
    print(f"   Fortschritt: {lesson['progress']*100:.0f}%")

    state = json.loads(STATE_PATH.read_text())
    results = {"lesson": lesson, "exercises": [], "timestamp": datetime.now().isoformat(timespec="seconds")}

    async with async_playwright() as p:
        browser = await _launch(p, True)
        ctx = await browser.new_context(storage_state=state, viewport={"width": 1400, "height": 900})
        page = await ctx.new_page()

        details = await get_lesson_details(page, lesson["url"])
        print(f"   📝 Aufgabenstellung: {details['description'][:150]}...")
        print(f"   🧩 Exercises: {len(details['exercise_ids'])}")

        for ex_id in details["exercise_ids"]:
            ex_result = {"exercise_id": ex_id, "attempts": []}
            feedback = ""
            solved = False

            for attempt in range(1, MAX_ATTEMPTS + 1):
                # Code generieren (mit Feedback aus vorherigem Versuch)
                code = await generate_code(details["description"], feedback=feedback)
                print(f"\n   🤖 Versuch {attempt}/{MAX_ATTEMPTS} für {ex_id[:8]}...:")
                print("   " + "\n   ".join(code.split("\n")[:8]))

                result = await solve_exercise(page, ex_id, code, dry_run=dry_run)
                result["attempt"] = attempt
                result["code"] = code
                ex_result["attempts"].append(result)

                if result.get("error"):
                    print(f"   ❌ {result['error']}")
                    break
                if dry_run:
                    print(f"   🏜️ Dry-Run — kein Review")
                    break

                # Ground Truth: Exercise-Status via task-status API prüfen
                api_status = await get_exercise_status(page, details, ex_id)
                if api_status == "passed":
                    print(f"   ✅ Bestanden (Versuch {attempt}, API-verifiziert)")
                    solved = True
                    break
                if api_status:
                    print(f"   🔍 API-Status: {api_status}")

                # Fallback: Heuristik (falls API-Status nicht verfügbar)
                if result.get("success") and api_status is None:
                    print(f"   ✅ Bestanden (Versuch {attempt}, Heuristik)")
                    solved = True
                    break
                print(f"   🔁 Nicht bestanden — Feedback wird verarbeitet")
                if result.get("review"):
                    print(f"   💬 Feedback: {result['review'][:120]}...")
                feedback = result.get("review", "") or result.get("output", "")

            ex_result["solved"] = solved or dry_run
            ex_result["final_code"] = ex_result["attempts"][-1].get("code", "") if ex_result["attempts"] else ""
            results["exercises"].append(ex_result)

        # Ground-Truth-Verifikation: Ist die Lektion wirklich abgeschlossen?
        if not dry_run:
            verification = await verify_lesson(page, details)
            results["verification"] = verification
            if verification.get("verified"):
                status = "✅ abgeschlossen" if verification.get("isCompleted") else "⬜ noch offen"
                print(f"\n   🔍 Verifikation: {status} "
                      f"({verification.get('exercises_passed', 0)}/{verification.get('exercises_total', 0)} Exercises passed)")
            else:
                print(f"\n   ⚠️ Verifikation nicht möglich: {verification.get('reason', '?')}")

            # Abschluss triggern: "Next subject" klickt → mark-syllabus-task-as-completed
            # (funktioniert auch für reine Lese-Lektionen ohne Exercises)
            # Nur wenn alle Exercises gelöst (oder keine vorhanden) — sonst würde
            # die Lektion unvollständig als abgeschlossen markiert.
            all_solved = all(ex.get("solved") for ex in results.get("exercises", []))
            # Nach dem Lösen ist die Seite auf der Exercise-URL — zurück zur Lektion
            if lesson["url"] not in page.url:
                await page.goto(lesson["url"], wait_until="domcontentloaded", timeout=60000)
                await page.wait_for_timeout(4000)
            next_btn = page.locator("button:has-text('Next subject')").first
            if all_solved and await next_btn.count() > 0:
                try:
                    await next_btn.click()
                    await page.wait_for_timeout(4000)
                    mark_completed(lesson["url"])
                    results["completed_via"] = "next_subject"
                    print(f"   ➡️ Abschluss markiert (Next subject)")
                except Exception as e:
                    print(f"   ⚠️ Next-subject-Klick fehlgeschlagen: {e}")

        await browser.close()

    # Speichern
    history = []
    if LESSONS_PATH.exists():
        history = json.loads(LESSONS_PATH.read_text())
    history.append(results)
    LESSONS_PATH.write_text(json.dumps(history[-50:], indent=2, ensure_ascii=False))
    print(f"\n💾 Gespeichert: {LESSONS_PATH}")

    # Insight-Notiz generieren (nur wenn wirklich gelöst, nicht dry-run)
    if not dry_run:
        await generate_insight(results)

    return results


# ---------------------------------------------------------------- Insights

async def generate_insight(results: dict) -> Path | None:
    """Lässt den LLM eine Lernnotiz zur Lektion schreiben → insights/masterschool/."""
    from src.ai.unified_llm_client import UnifiedLLMClient

    lesson = results.get("lesson", {})
    exercises = results.get("exercises", [])
    if not exercises:
        return None

    client = UnifiedLLMClient(agent_type="coder")
    if not client.is_available():
        return None

    # Kontext für den LLM: Beschreibung + finale Codes + Reviews
    parts = [f"Lektion: {lesson.get('url', '?')}"]
    for ex in exercises:
        parts.append(f"\n### Exercise {ex.get('exercise_id', '?')[:8]}")
        parts.append(f"Finaler Code:\n```python\n{ex.get('final_code', '')}\n```")
        last = ex.get("attempts", [{}])[-1]
        if last.get("review"):
            parts.append(f"Reviewer-Feedback: {last['review']}")
    context = "\n".join(parts)

    system = (
        "Du bist ein Lernassistent. Fasse die gelöste Programmieraufgabe als "
        "kompakte Lernnotiz zusammen: Kernkonzept, Lösungsidee, typische Fehler, "
        "Merksatz. Maximal 200 Wörter, Markdown."
    )
    resp = await client.get_text_response(system, context)
    if not resp.get("success"):
        return None
    note = resp.get("text", "") or resp.get("content", "")
    if not note.strip():
        return None

    # Dateiname: Datum + Exercise-Kürzel
    slug = lesson.get("element_id", "lesson")[:8]
    date = datetime.now().strftime("%Y-%m-%d")
    INSIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    path = INSIGHTS_DIR / f"{date}-{slug}.md"
    path.write_text(
        f"# Masterschool Insight — {date}\n\n"
        f"**Quelle:** {lesson.get('url', '?')}\n\n"
        f"{note.strip()}\n",
        encoding="utf-8",
    )
    print(f"🧠 Insight gespeichert: {path}")
    return path


async def solve_all(max_lessons: int = 50) -> None:
    """Löst sequentiell alle unvollständigen Lektionen.

    Nach jeder Lektion wird der Fortschritt neu geholt, damit
    neu freigeschaltete Lektionen erkannt werden.
    """
    from scripts.masterschool.progress import fetch_progress, summarize

    solved = 0
    attempted: set[str] = set()
    for i in range(max_lessons):
        lesson = find_next_lesson(skip_urls=attempted)
        if not lesson:
            print("\n🎉 Alle Lektionen abgeschlossen (oder keine mit providerUrl übrig)!")
            break
        attempted.add(lesson["url"])
        print(f"\n{'='*60}\n🔄 Lektion {i+1}/{max_lessons}: {lesson['url']}")
        try:
            results = await solve_next_lesson(dry_run=False, lesson=lesson)
        except Exception as e:
            print(f"❌ Lektion fehlgeschlagen: {e}")
            results = {"exercises": []}
        ok = sum(1 for ex in results.get("exercises", []) if ex.get("solved"))
        total = len(results.get("exercises", []))
        print(f"📊 Ergebnis: {ok}/{total} Exercises gelöst")
        solved += 1

        # Fortschritt aktualisieren → nächste Lektion ggf. neu freigeschaltet
        try:
            data = await fetch_progress()
            summary = summarize(data)
            PROGRESS_PATH.write_text(json.dumps({"raw": data, "summary": summary}, indent=2, ensure_ascii=False))
            print(f"📈 Gesamt: {summary['overall']['lessons_done']}/{summary['overall']['lessons_total']} "
                  f"({summary['overall']['percent']}%)")
        except Exception as e:
            print(f"⚠️ Fortschritts-Update fehlgeschlagen: {e}")

        # Kleine Pause zwischen Lektionen (Server schonen)
        await asyncio.sleep(5)

    print(f"\n🏁 Fertig: {solved} Lektionen verarbeitet")

    # RAG-Index aktualisieren (falls Supabase-Tabelle existiert)
    try:
        from scripts.masterschool.rag import index as rag_index
        print("\n🔎 Aktualisiere semantischen Index ...")
        await rag_index()
    except Exception as e:
        print(f"⚠️ RAG-Index übersprungen: {type(e).__name__}: {e}")


async def main() -> None:
    if "--next" in sys.argv:
        lesson = find_next_lesson()
        if lesson:
            print(f"Nächste Lektion: {lesson['url']}")
            print(f"Fortschritt: {lesson['progress']*100:.0f}%")
        else:
            print("Keine unvollständige Lektion gefunden 🎉")
        return

    if "--all" in sys.argv:
        max_lessons = 50
        for arg in sys.argv:
            if arg.startswith("--max="):
                max_lessons = int(arg.split("=", 1)[1])
        await solve_all(max_lessons=max_lessons)
        return

    dry = "--dry" in sys.argv
    if "--solve" in sys.argv or dry:
        await solve_next_lesson(dry_run=dry)
        return

    print("Verwendung: --next | --solve [--dry] | --all [--max=N]")


if __name__ == "__main__":
    asyncio.run(main())
