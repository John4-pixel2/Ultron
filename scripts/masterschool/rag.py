"""
Masterschool RAG — semantische Suche über Insights & Lessons via Supabase pgvector.

Embeddings: sentence-transformers all-MiniLM-L6-v2 (lokal, 384 Dimensionen,
kein API-Key nötig). Tabelle: masterschool_embeddings (vector(384)).

Aufruf:
  .venv/bin/python -m scripts.masterschool.rag --setup     # SQL für Supabase ausgeben
  .venv/bin/python -m scripts.masterschool.rag --index     # Insights + Lessons indizieren
  .venv/bin/python -m scripts.masterschool.rag --search "Decorator"  # Test-Suche
"""
import asyncio
import json
import os
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(PROJECT_ROOT / ".env")

INSIGHTS_DIR = PROJECT_ROOT / "insights" / "masterschool"
LESSONS_PATH = PROJECT_ROOT / "data" / "masterschool_lessons.json"
TABLE = "masterschool_embeddings"
EMBED_MODEL = "all-MiniLM-L6-v2"
EMBED_DIM = 384
CHUNK_SIZE = 1200
CHUNK_OVERLAP = 200

SETUP_SQL = f"""
-- Masterschool RAG: Insights & Lessons semantisch durchsuchbar
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS {TABLE} (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    content TEXT NOT NULL,
    source TEXT NOT NULL,          -- z.B. 'insight:2026-12-07-abc123' oder 'lesson:<url>'
    kind TEXT NOT NULL,            -- 'insight' | 'lesson'
    metadata JSONB,
    embedding vector({EMBED_DIM}),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_{TABLE}_kind ON {TABLE}(kind);
CREATE INDEX IF NOT EXISTS idx_{TABLE}_source ON {TABLE}(source);

-- Cosine-Similarity-Suche (1 - Distanz = Similarity)
CREATE OR REPLACE FUNCTION {TABLE}_search(
    query_embedding vector({EMBED_DIM}),
    match_count INT DEFAULT 8,
    kind_filter TEXT DEFAULT NULL
)
RETURNS TABLE(content TEXT, source TEXT, kind TEXT, similarity FLOAT)
LANGUAGE sql
AS $$
    SELECT
        e.content,
        e.source,
        e.kind,
        1 - (e.embedding <=> query_embedding) AS similarity
    FROM {TABLE} e
    WHERE (kind_filter IS NULL OR e.kind = kind_filter)
    ORDER BY e.embedding <=> query_embedding
    LIMIT match_count;
$$;
"""


# ---------------------------------------------------------------- Embeddings

_model = None


def get_model():
    """Lazy-Load des Sentence-Transformer-Modells (einmalig)."""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        print(f"🧠 Lade Embedding-Modell '{EMBED_MODEL}' (erster Start kann dauern) ...")
        _model = SentenceTransformer(EMBED_MODEL)
    return _model


def embed(texts: list[str]) -> list[list[float]]:
    """Erzeugt Embeddings für eine Liste von Texten."""
    model = get_model()
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return [v.tolist() for v in vectors]


# ---------------------------------------------------------------- Supabase

def get_client():
    from supabase import create_client
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    if not url or not key:
        raise RuntimeError("SUPABASE_URL/SUPABASE_KEY fehlen in .env")
    return create_client(url, key)


# ---------------------------------------------------------------- Chunking

def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Simple zeichenbasierte Chunking mit Überlappung."""
    text = text.strip()
    if len(text) <= size:
        return [text] if text else []
    chunks = []
    start = 0
    while start < len(text):
        end = start + size
        # An Satzgrenze abschneiden wenn möglich
        if end < len(text):
            for sep in ("\n\n", "\n", ". ", " "):
                cut = text.rfind(sep, start + size // 2, end)
                if cut > start:
                    end = cut + len(sep)
                    break
        chunks.append(text[start:end].strip())
        start = end - overlap
    return [c for c in chunks if c]


def collect_documents() -> list[dict]:
    """Sammelt alle indexierbaren Dokumente: Insights + Lesson-Snippets."""
    docs = []

    # Insights
    if INSIGHTS_DIR.exists():
        for path in sorted(INSIGHTS_DIR.glob("*.md")):
            if path.name == "SAMMEL.md":
                continue
            content = path.read_text(encoding="utf-8")
            for i, chunk in enumerate(chunk_text(content)):
                docs.append({
                    "content": chunk,
                    "source": f"insight:{path.name}" + (f"#{i}" if i else ""),
                    "kind": "insight",
                    "metadata": {"file": path.name, "chunk": i},
                })

    # Lessons: pro Exercise ein Dokument (Aufgabe + Code + Feedback)
    if LESSONS_PATH.exists():
        try:
            lessons = json.loads(LESSONS_PATH.read_text())
        except Exception:
            lessons = []
        for li, lesson in enumerate(lessons):
            url = lesson.get("lesson", {}).get("url", f"lesson-{li}")
            for ex in lesson.get("exercises", []):
                parts = [f"Lektion: {url}"]
                parts.append(f"Exercise: {ex.get('exercise_id', '?')}")
                if ex.get("final_code"):
                    parts.append(f"Lösungscode:\n```python\n{ex['final_code']}\n```")
                for att in ex.get("attempts", []):
                    if att.get("review"):
                        parts.append(f"Reviewer-Feedback: {att['review']}")
                text = "\n".join(parts)
                for i, chunk in enumerate(chunk_text(text, size=2000, overlap=300)):
                    docs.append({
                        "content": chunk,
                        "source": f"lesson:{url}:{ex.get('exercise_id', '?')[:8]}#{i}",
                        "kind": "lesson",
                        "metadata": {"lesson_url": url, "exercise": ex.get("exercise_id"), "chunk": i},
                    })
    return docs


# ---------------------------------------------------------------- Aktionen

async def index() -> None:
    """Indiziert alle Insights + Lessons in Supabase."""
    docs = collect_documents()
    if not docs:
        print("❌ Keine Dokumente gefunden — erst Lektionen lösen (--solve/--all)")
        return
    print(f"📚 {len(docs)} Dokumente zu indizieren ...")

    client = get_client()

    # Prüfen ob Tabelle existiert
    try:
        client.table(TABLE).select("id").limit(1).execute()
    except Exception as e:
        print(f"❌ Tabelle '{TABLE}' nicht erreichbar: {e}")
        print("👉 Einmalig --setup SQL im Supabase SQL Editor ausführen")
        return

    # Löschen alter Masterschool-Einträge (idempotent)
    try:
        client.table(TABLE).delete().neq("source", "__never__").execute()
        print("🧹 Alte Einträge gelöscht")
    except Exception as e:
        print(f"⚠️ Cleanup fehlgeschlagen: {e}")

    # Embeddings in Batches
    batch_size = 32
    total = 0
    for i in range(0, len(docs), batch_size):
        batch = docs[i:i + batch_size]
        vectors = embed([d["content"] for d in batch])
        rows = [
            {
                "content": d["content"],
                "source": d["source"],
                "kind": d["kind"],
                "metadata": d["metadata"],
                "embedding": v,
            }
            for d, v in zip(batch, vectors)
        ]
        client.table(TABLE).insert(rows).execute()
        total += len(rows)
        print(f"   ✅ {total}/{len(docs)}")

    print(f"🎉 Indizierung fertig: {total} Chunks in '{TABLE}'")


async def search(query: str, top_k: int = 8) -> list[dict]:
    """Semantische Suche — gibt [{'content','source','kind','similarity'}] zurück."""
    client = get_client()
    vec = embed([query])[0]
    result = client.rpc(
        f"{TABLE}_search",
        {"query_embedding": vec, "match_count": top_k},
    ).execute()
    return result.data or []


async def main() -> None:
    args = sys.argv[1:]

    if "--setup" in args:
        print(SETUP_SQL)
        print("\n👉 Diesen SQL-Block im Supabase SQL Editor ausführen "
              "(Dashboard → SQL Editor → New query → Run)")
        return

    if "--index" in args:
        await index()
        return

    if "--search" in args:
        idx = args.index("--search")
        query = " ".join(args[idx + 1:]) if idx + 1 < len(args) else ""
        if not query:
            print("Verwendung: --search <anfrage>")
            return
        results = await search(query)
        for r in results:
            print(f"\n[{r['kind']}] {r['source']} (sim={r['similarity']:.3f})")
            print(r["content"][:300].replace("\n", " ") + "...")
        return

    print("Verwendung: --setup | --index | --search <anfrage>")


if __name__ == "__main__":
    asyncio.run(main())
