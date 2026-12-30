"""
Masterschool Mentor — beantwortet Fragen auf Basis des Gelernten.

Wissensquellen:
  - insights/masterschool/*.md      (LLM-Lernnotizen pro Lektion)
  - data/masterschool_lessons.json  (Aufgabenstellungen, Codes, Reviews)
  - data/masterschool_progress.json (Programmstruktur, Fortschritt)

Retrieval: Keyword-Overlap-Scoring (kein Embedding nötig für den Anfang).
Antwort: UnifiedLLMClient im Mentor-Modus (erklärt, fasst zusammen,
stellt Rückfragen — wie ein guter Mentor, nicht nur eine Lösungsausgabe).

Aufruf:
  .venv/bin/python -m scripts.masterschool.mentor --ask "Was ist eine Liste in Python?"
  .venv/bin/python -m scripts.masterschool.mentor "Erklär mir Decorators"
  .venv/bin/python -m scripts.masterschool.mentor --list
  .venv/bin/python -m scripts.masterschool.mentor --consolidate
"""
import asyncio
import json
import re
import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
INSIGHTS_DIR = PROJECT_ROOT / "insights" / "masterschool"
LESSONS_PATH = PROJECT_ROOT / "data" / "masterschool_lessons.json"
PROGRESS_PATH = PROJECT_ROOT / "data" / "masterschool_progress.json"
SAMMEL_PATH = INSIGHTS_DIR / "SAMMEL.md"

STOPWORDS = {
    "der", "die", "das", "den", "dem", "des", "ein", "eine", "einen", "und",
    "oder", "aber", "in", "im", "am", "an", "auf", "aus", "bei", "mit", "von",
    "zu", "zum", "zur", "für", "ist", "sind", "war", "waren", "sei", "wie",
    "was", "wer", "wann", "wo", "warum", "welche", "welcher", "welches",
    "ich", "du", "er", "sie", "es", "wir", "ihr", "mir", "mich", "dir",
    "the", "a", "an", "is", "are", "was", "how", "why", "what", "which",
    "to", "of", "in", "on", "for", "and", "or", "it", "this", "that",
    "erklär", "erklaer", "erkläre", "bitte", "kannst", "kann", "mir",
}


def _tokens(text: str) -> set[str]:
    """Extrahiert Meaningful-Tokens (lowercase, >=3 Zeichen, keine Stopwords)."""
    words = re.findall(r"[a-zA-ZäöüÄÖÜß_][a-zA-ZäöüÄÖÜß0-9_]*", text.lower())
    return {w for w in words if len(w) >= 3 and w not in STOPWORDS}


def load_insights() -> list[dict]:
    """Lädt alle Insight-Dateien (außer SAMMEL.md)."""
    if not INSIGHTS_DIR.exists():
        return []
    insights = []
    for path in sorted(INSIGHTS_DIR.glob("*.md")):
        if path.name == "SAMMEL.md":
            continue
        insights.append({
            "path": path,
            "name": path.name,
            "content": path.read_text(encoding="utf-8"),
        })
    return insights


def load_lessons() -> list[dict]:
    """Lädt Lessons-History (letzte 50 Einträge)."""
    if not LESSONS_PATH.exists():
        return []
    try:
        return json.loads(LESSONS_PATH.read_text())
    except Exception:
        return []


def retrieve_keywords(question: str, top_k: int = 5) -> list[dict]:
    """Keyword-Overlap-Retrieval (Fallback ohne Supabase)."""
    q_tokens = _tokens(question)
    if not q_tokens:
        return []

    scored = []
    for ins in load_insights():
        ins_tokens = _tokens(ins["content"])
        overlap = len(q_tokens & ins_tokens)
        if overlap:
            scored.append({**ins, "score": overlap, "kind": "insight"})

    # Lessons: Beschreibung + finaler Code als Suchraum
    for lesson in load_lessons():
        text_parts = []
        for ex in lesson.get("exercises", []):
            text_parts.append(ex.get("final_code", ""))
            for att in ex.get("attempts", []):
                text_parts.append(att.get("review", ""))
        text = " ".join(text_parts)
        lt = _tokens(text)
        overlap = len(q_tokens & lt)
        if overlap:
            scored.append({
                "kind": "lesson",
                "name": lesson.get("lesson", {}).get("url", "?")[-40:],
                "content": text[:3000],
                "score": overlap,
            })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]


async def ask(question: str, top_k: int = 5) -> str:
    """Beantwortet eine Frage als Mentor auf Basis des Gelernten."""
    from src.ai.unified_llm_client import UnifiedLLMClient

    client = UnifiedLLMClient(agent_type="mentor")
    if not client.is_available():
        raise RuntimeError("LLM nicht verfügbar")

    # 1) Semantische Suche via Supabase pgvector (falls indiziert)
    context_items = []
    try:
        from scripts.masterschool.rag import search as rag_search
        results = await rag_search(question, top_k=top_k)
        context_items = [
            {
                "kind": r.get("kind", "rag"),
                "name": r.get("source", "?"),
                "content": r.get("content", ""),
                "score": r.get("similarity", 0),
            }
            for r in results
        ]
        if context_items:
            print(f"🔎 Semantisch: {len(context_items)} Treffer")
    except Exception as e:
        print(f"⚠️ RAG-Suche nicht verfügbar ({type(e).__name__}) — Keyword-Fallback")

    # 2) Keyword-Fallback
    if not context_items:
        context_items = retrieve_keywords(question, top_k=top_k)

    if not context_items:
        # Fallback: letzte Insights als Kontext
        all_ins = load_insights()
        context_items = [{"kind": "insight", "name": i["name"], "content": i["content"][:1500]}
                         for i in all_ins[-3:]]

    context = "\n\n---\n\n".join(
        f"[{item['kind']}: {item['name']}]\n{item['content'][:2000]}"
        for item in context_items
    )
    if not context.strip():
        context = "(kein Kurs-Material gefunden — allgemeine Frage)"

    system = (
        "Du bist ein erfahrener Programmier-Mentor für einen Masterschool-Teilnehmer. "
        "Beantworte die Frage des Schülers auf Basis des bereitgestellten Kontexts "
        "(Lernnotizen und gelöste Aufgaben aus dem Kurs).\n\n"
        "Regeln:\n"
        "- Erkläre verständlich, mit Beispielen wo sinnvoll.\n"
        "- Wenn der Kontext die Frage nicht vollständig beantwortet, sage das ehrlich "
        "  und ergänze nur Alltagswissen, das klar als solches markiert ist.\n"
        "- Stelle am Ende eine kurze Denkfrage, damit der Schüler selbst mitdenkt "
        "  (Mentor-Stil, nicht nur Lösungsausgabe).\n"
        "- Antworte auf Deutsch, es sei denn die Frage ist auf Englisch.\n"
        "- Maximal 300 Wörter."
    )
    user = f"Kontext aus dem Kurs:\n\n{context}\n\n---\n\nFrage des Schülers: {question}"

    resp = await client.get_text_response(system, user)
    if not resp.get("success"):
        raise RuntimeError(f"LLM-Fehler: {resp.get('error', '?')}")
    return resp.get("text", "") or resp.get("content", "")


def consolidate() -> Path:
    """Fasst alle Insights zu SAMMEL.md zusammen (chronologisch)."""
    insights = load_insights()
    if not insights:
        raise RuntimeError("Keine Insights vorhanden — erst Lektionen lösen")

    lines = [
        "# Masterschool — Konsolidierte Lernnotizen",
        f"_Generiert: {datetime.now().strftime('%Y-%m-%d %H:%M')}_",
        f"_Anzahl Insights: {len(insights)}_\n",
    ]
    for ins in insights:
        lines.append(f"\n---\n\n{ins['content'].strip()}\n")

    SAMMEL_PATH.write_text("\n".join(lines), encoding="utf-8")
    return SAMMEL_PATH


def list_insights() -> None:
    insights = load_insights()
    lessons = load_lessons()
    print(f"🧠 Insights: {len(insights)} Dateien in {INSIGHTS_DIR}")
    for ins in insights:
        print(f"   📄 {ins['name']}")
    print(f"📚 Lessons-History: {len(lessons)} Einträge in {LESSONS_PATH}")
    if PROGRESS_PATH.exists():
        try:
            prog = json.loads(PROGRESS_PATH.read_text())
            s = prog.get("summary", {}).get("overall", {})
            print(f"📈 Fortschritt: {s.get('lessons_done', '?')}/{s.get('lessons_total', '?')} "
                  f"({s.get('percent', '?')}%)")
        except Exception:
            pass


async def main() -> None:
    args = sys.argv[1:]

    if "--list" in args:
        list_insights()
        return

    if "--consolidate" in args:
        path = consolidate()
        print(f"✅ Konsolidiert: {path}")
        return

    # Frage: --ask "..." oder positional
    question = None
    if "--ask" in args:
        idx = args.index("--ask")
        if idx + 1 < len(args):
            question = " ".join(args[idx + 1:])
    elif args:
        question = " ".join(args)

    if not question:
        print("Verwendung:")
        print('  mentor --ask "Was ist eine Liste in Python?"')
        print("  mentor --list")
        print("  mentor --consolidate")
        return

    print(f"❓ Frage: {question}")
    print("\n🧑‍🏫 Mentor antwortet ...\n")
    answer = await ask(question)
    print(answer)


if __name__ == "__main__":
    asyncio.run(main())
