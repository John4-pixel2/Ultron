#!/usr/bin/env python3
"""Sync lokaler Sommelier-Daten nach Supabase (idempotent, ohne Schema-Änderung).

Quellen -> Ziele:
  data/swarm_approvals.json           -> agent_activities (agent_type=sommelier_approval, 1 Zeile je Approval)
  logs/swarm/sommelier_chat.jsonl     -> agent_activities (agent_type=mentor_chat)
  logs/ultron/gateway_chat.jsonl      -> agent_activities (agent_type=mentor_chat)
  data/knowledge_base.db (knowledge)  -> knowledge_base

IDs sind deterministische UUIDv5, Upserts per on_conflict=id -> mehrfach ausführbar.
Braucht SUPABASE_URL + SUPABASE_KEY (service_role, umgeht RLS) aus .env.

Usage:
  venv_ai_core/bin/python scripts/supabase_sync.py --dry-run
  venv_ai_core/bin/python scripts/supabase_sync.py
  venv_ai_core/bin/python scripts/supabase_sync.py --only approvals,chats
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import sqlite3
import sys
import uuid
from datetime import datetime
from pathlib import Path

import requests
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

URL = (os.getenv("SUPABASE_URL") or "").rstrip("/")
KEY = os.getenv("SUPABASE_KEY") or ""
STATE_PATH = PROJECT_ROOT / "data" / "supabase_sync_state.json"

NS = uuid.UUID("6f1d7a2c-3b4e-5c6d-8e9f-0a1b2c3d4e5f")  # fester Namensraum für stabile IDs


def _role() -> str:
    try:
        payload = KEY.split(".")[1]
        payload += "=" * (-len(payload) % 4)
        return str(json.loads(base64.urlsafe_b64decode(payload)).get("role") or "")
    except Exception:
        return ""


def _headers() -> dict:
    return {
        "apikey": KEY,
        "Authorization": f"Bearer {KEY}",
        "Content-Type": "application/json",
    }


def _upsert(table: str, rows: list[dict], conflict: str = "id", batch: int = 200) -> int:
    sent = 0
    for i in range(0, len(rows), batch):
        chunk = rows[i:i + batch]
        resp = requests.post(
            f"{URL}/rest/v1/{table}",
            headers={**_headers(), "Prefer": "resolution=merge-duplicates,return=minimal"},
            params={"on_conflict": conflict},
            data=json.dumps(chunk, ensure_ascii=False, default=str).encode("utf-8"),
            timeout=30,
        )
        if resp.status_code >= 400:
            raise RuntimeError(f"{table} batch {i // batch}: HTTP {resp.status_code} {resp.text[:300]}")
        sent += len(chunk)
    return sent


def collect_approvals() -> list[dict]:
    path = PROJECT_ROOT / "data" / "swarm_approvals.json"
    if not path.exists():
        return []
    store = json.loads(path.read_text(encoding="utf-8"))
    items = store.get("items") or {}
    rows = []
    for item_id, item in items.items():
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or "?")
        status = str(item.get("status") or "?")
        rows.append({
            "id": str(uuid.uuid5(NS, f"approval:{item_id}")),
            "agent_type": "sommelier_approval",
            "activity": f"{status} · {title}"[:500],
            "session_id": item_id,
            "metadata": {
                "sync": "ultron_sync",
                "kind": "approval",
                "item": item,
                "store_updated_at": store.get("updated_at"),
            },
            "created_at": item.get("created_at") or store.get("updated_at") or None,
        })
    return rows


def collect_chats() -> list[dict]:
    sources = [
        ("sommelier_chat", PROJECT_ROOT / "logs" / "swarm" / "sommelier_chat.jsonl"),
        ("gateway_chat", PROJECT_ROOT / "logs" / "ultron" / "gateway_chat.jsonl"),
    ]
    rows = []
    for label, path in sources:
        if not path.exists():
            continue
        for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            ts = str(rec.get("timestamp") or "")
            question = str(rec.get("question") or "")
            channel = str(rec.get("channel") or label)
            rows.append({
                "id": str(uuid.uuid5(NS, f"chat:{label}:{ts}:{question}")),
                "agent_type": "mentor_chat",
                "activity": f"{label} · {question[:140]}"[:500],
                "session_id": channel[:100],
                "metadata": {
                    "sync": "ultron_sync",
                    "kind": "chat",
                    "source": f"logs/{'swarm' if label == 'sommelier_chat' else 'ultron'}/{label}.jsonl",
                    "record": rec,
                },
                "created_at": ts or None,
            })
    return rows


def collect_knowledge() -> list[dict]:
    db = PROJECT_ROOT / "data" / "knowledge_base.db"
    if not db.exists():
        return []
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        cols = [r[1] for r in con.execute("PRAGMA table_info(knowledge)")]
        if not cols:
            return []
        select = "id, category, source, content, confidence, created_at, updated_at"
        rows = []
        for rid, category, source, content, confidence, created_at, updated_at in con.execute(
            f"SELECT {select} FROM knowledge"
        ):
            title = f"{source} · {category}"[:300]
            rows.append({
                "id": str(uuid.uuid5(NS, f"knowledge:{rid}")),
                "title": title,
                "content": content or "",
                "category": category or "general",
                "verified": float(confidence or 0) >= 0.7,
                "created_at": created_at or None,
                "updated_at": updated_at or None,
            })
        return rows
    finally:
        con.close()


JOBS = {
    "approvals": ("agent_activities", collect_approvals),
    "chats": ("agent_activities", collect_chats),
    "knowledge": ("knowledge_base", collect_knowledge),
}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="nur zählen, nichts schreiben")
    ap.add_argument("--only", default="", help="Komma-Liste: approvals,chats,knowledge")
    ap.add_argument("--batch", type=int, default=200)
    args = ap.parse_args()

    if not URL or not KEY:
        print("❌ SUPABASE_URL / SUPABASE_KEY fehlen in .env")
        return 1
    role = _role()
    if role != "service_role":
        print(f"❌ SUPABASE_KEY hat Rolle '{role or '?'}' — Schreiben braucht service_role (RLS).")
        return 1

    only = [k.strip() for k in args.only.split(",") if k.strip()] or list(JOBS)
    unknown = [k for k in only if k not in JOBS]
    if unknown:
        print(f"❌ Unbekannte Ziele: {unknown} (erlaubt: {', '.join(JOBS)})")
        return 1

    summary: dict[str, int] = {}
    errors: list[str] = []
    for kind in only:
        table, collect = JOBS[kind]
        rows = collect()
        summary[kind] = len(rows)
        print(f"[{kind}] {len(rows)} Zeilen -> {table}")
        if args.dry_run or not rows:
            continue
        try:
            sent = _upsert(table, rows, batch=args.batch)
            print(f"[{kind}] ✅ {sent} Zeilen synchronisiert")
        except Exception as exc:
            errors.append(f"{kind}: {exc}")
            print(f"[{kind}] ❌ {exc}")

    if args.dry_run:
        print("Dry-Run: nichts geschrieben.")
        return 0

    state = {
        "last_run": datetime.now().isoformat(timespec="seconds"),
        "mode": "apply",
        "only": only,
        "rows": summary,
        "errors": errors,
    }
    try:
        STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except OSError:
        pass
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
