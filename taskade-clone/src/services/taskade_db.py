"""
Taskade DB service - shared Supabase access with honest error surfacing.
"""
from fastapi import HTTPException
from src.config import settings

_client = None


def get_client():
    global _client
    if _client is None:
        from supabase import create_client
        _client = create_client(settings.supabase_url, settings.supabase_key)
    return _client


def _run(table, builder):
    try:
        return builder(get_client().table(table)).execute().data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=503, detail="Supabase '%s' nicht verfuegbar: %s" % (table, str(e)[:200]))


def insert_row(table, payload):
    return _run(table, lambda t: t.insert(payload))


def select_rows(table, filters=None, limit=100):
    def build(t):
        q = t.select("*").limit(limit)
        for col, val in (filters or {}).items():
            if val is not None:
                q = q.eq(col, val)
        return q.order("created_at", desc=True)
    return _run(table, build)


def select_one(table, row_id):
    rows = _run(table, lambda t: t.select("*").eq("id", str(row_id)).limit(1))
    if not rows:
        raise HTTPException(status_code=404, detail="%s %s nicht gefunden" % (table, row_id))
    return rows[0]


def update_row(table, row_id, payload):
    rows = _run(table, lambda t: t.update(payload).eq("id", str(row_id)))
    if not rows:
        raise HTTPException(status_code=404, detail="%s %s nicht gefunden" % (table, row_id))
    return rows[0]


def delete_row(table, row_id):
    _run(table, lambda t: t.delete().eq("id", str(row_id)))
    return {"deleted": str(row_id)}
