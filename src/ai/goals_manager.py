"""
Goals Manager — Persistente Ziele & Meilensteine für den Master Sommelier.

Speicher: data/goals.json
Struktur:
{
  "goals": [
    {
      "id": "goal-20261206-001",
      "title": "...",
      "description": "...",
      "status": "active|completed|archived",
      "created_at": "ISO",
      "completed_at": null,
      "milestones": [
        {"id": "ms-...", "title": "...", "status": "pending|completed", "created_at": "...", "completed_at": null}
      ]
    }
  ]
}
"""
import json
import re
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
GOALS_PATH = PROJECT_ROOT / "data" / "goals.json"


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _load() -> Dict[str, Any]:
    if GOALS_PATH.exists():
        try:
            return json.loads(GOALS_PATH.read_text())
        except Exception:
            pass
    return {"goals": []}


def _save(data: Dict[str, Any]) -> None:
    GOALS_PATH.parent.mkdir(parents=True, exist_ok=True)
    GOALS_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False))


def _new_id(prefix: str) -> str:
    return f"{prefix}-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6]}"


# ---------------------------------------------------------------- CRUD

def list_goals(status: Optional[str] = None) -> List[Dict[str, Any]]:
    goals = _load().get("goals", [])
    if status:
        goals = [g for g in goals if g.get("status") == status]
    return goals


def get_goal(goal_id: str) -> Optional[Dict[str, Any]]:
    for g in _load().get("goals", []):
        if g.get("id") == goal_id:
            return g
    return None


def create_goal(title: str, description: str = "") -> Dict[str, Any]:
    data = _load()
    goal = {
        "id": _new_id("goal"),
        "title": title.strip(),
        "description": description.strip(),
        "status": "active",
        "created_at": _now(),
        "completed_at": None,
        "milestones": [],
    }
    data["goals"].append(goal)
    _save(data)
    return goal


def add_milestone(goal_id: str, title: str) -> Optional[Dict[str, Any]]:
    data = _load()
    for g in data["goals"]:
        if g.get("id") == goal_id:
            ms = {
                "id": _new_id("ms"),
                "title": title.strip(),
                "status": "pending",
                "created_at": _now(),
                "completed_at": None,
            }
            g.setdefault("milestones", []).append(ms)
            _save(data)
            return ms
    return None


def complete_milestone(goal_id: str, milestone_id: str) -> bool:
    data = _load()
    for g in data["goals"]:
        if g.get("id") == goal_id:
            for ms in g.get("milestones", []):
                if ms.get("id") == milestone_id and ms.get("status") == "pending":
                    ms["status"] = "completed"
                    ms["completed_at"] = _now()
                    _save(data)
                    return True
    return False


def complete_goal(goal_id: str) -> bool:
    data = _load()
    for g in data["goals"]:
        if g.get("id") == goal_id and g.get("status") == "active":
            g["status"] = "completed"
            g["completed_at"] = _now()
            _save(data)
            return True
    return False


def delete_goal(goal_id: str) -> bool:
    data = _load()
    before = len(data["goals"])
    data["goals"] = [g for g in data["goals"] if g.get("id") != goal_id]
    if len(data["goals"]) != before:
        _save(data)
        return True
    return False


# ---------------------------------------------------------------- Intent-Parsing

_GOAL_KEYWORDS = ("ziel", "goal", "meilenstein", "milestone")


def is_goal_request(text: str) -> bool:
    t = text.lower()
    return any(k in t for k in _GOAL_KEYWORDS)


def parse_goal_command(text: str) -> Dict[str, Any]:
    """
    Erkennt einfache Goal-Befehle (case-insensitive, Original-Titel bleiben erhalten):
      'erstelle Ziel X' / 'neues Ziel: X'
      'zeige Ziele' / 'meine Ziele'
      'Milestone zu Ziel X: Y' / 'füge Meilenstein ... hinzu'
      'abschließen' / 'complete' (mit ID oder Titel)
    Gibt {"action": ..., ...} zurück.
    """
    t = text.strip()
    tl = t.lower()

    # Auflisten
    if re.search(r"(zeige|zeig|list|welche|meine)\s+(ziele|goals|meilensteine|milestones)", tl) or tl in ("ziele", "goals", "meine ziele"):
        return {"action": "list"}

    # Erstellen (Original-Case für Titel)
    m = re.match(r"(?:erstelle|erstell|neues?|new|lege an|anlegen)\s*(?:ein\s+)?(?:ziel|goal)\s*[:\-]?\s*(.+)", t, re.IGNORECASE)
    if m:
        return {"action": "create_goal", "title": m.group(1).strip()}

    # Milestone hinzufügen: 'milestone zu <ziel-titel>: <ms-titel>' (greedy goal_ref, Doppelpunkt als Trenner)
    m = re.match(r"(?:milestone|meilenstein)\s+(?:zu|für|for)\s+(.+?)\s*[:：]\s*(.+)", t, re.IGNORECASE)
    if m:
        return {"action": "add_milestone", "goal_ref": m.group(1).strip(), "title": m.group(2).strip()}
    m = re.match(r"(?:füge|fuege|add)\s+(?:einen?\s+)?(?:milestone|meilenstein)\s+(.+?)\s+(?:zu|für|for)\s+(?:ziel|goal)\s+(.+)", t, re.IGNORECASE)
    if m:
        return {"action": "add_milestone", "title": m.group(1).strip(), "goal_ref": m.group(2).strip()}

    # Abschließen (Milestone oder Goal)
    if re.search(r"(abschließen|abschliessen|complete|erledigt|fertig)", tl):
        rest = re.sub(r"(abschließen|abschliessen|complete|erledigt|fertig|den|die|das|milestone|meilenstein|ziel|goal)", "", tl).strip(" :-")
        return {"action": "complete", "ref": rest}

    # Löschen
    if re.search(r"(lösche|loesche|delete|entferne)\s+(?:ziel|goal|milestone|meilenstein)", tl):
        rest = re.sub(r"(lösche|loesche|delete|entferne|den|die|das|ziel|goal|milestone|meilenstein)", "", tl).strip(" :-")
        return {"action": "delete", "ref": rest}

    return {"action": "unknown"}


def _find_goal_by_ref(ref: str) -> Optional[Dict[str, Any]]:
    """Findet Goal per ID oder Titel-Substring."""
    ref_l = ref.lower().strip()
    for g in list_goals():
        if g.get("id", "").lower() == ref_l:
            return g
    for g in list_goals():
        if ref_l and ref_l in g.get("title", "").lower():
            return g
    return None


def _find_milestone(goal: Dict[str, Any], ref: str) -> Optional[Dict[str, Any]]:
    ref_l = ref.lower().strip()
    for ms in goal.get("milestones", []):
        if ms.get("id", "").lower() == ref_l or ref_l in ms.get("title", "").lower():
            return ms
    return None


# ---------------------------------------------------------------- Ausführung

def execute_command(text: str) -> Optional[str]:
    """
    Führt einen Goal-Befehl aus und gibt eine formatierte deutsche Antwort zurück.
    Gibt None zurück, wenn der Text kein Goal-Befehl ist.
    """
    if not is_goal_request(text):
        # Fallback: 'abschließen X' / 'lösche X' ohne Goal-Keyword,
        # wenn X auf ein vorhandenes Ziel/Meilenstein passt
        tl = text.lower()
        if not re.search(r"(abschließen|abschliessen|complete|erledigt|fertig|lösche|loesche|delete|entferne)", tl):
            return None
        matched = False
        for g in list_goals():
            if g.get("title", "").lower() in tl:
                matched = True
                break
            for ms in g.get("milestones", []):
                if ms.get("title", "").lower() in tl:
                    matched = True
                    break
            if matched:
                break
        if not matched:
            return None
    cmd = parse_goal_command(text)
    action = cmd.get("action")

    if action == "list":
        goals = list_goals()
        if not goals:
            return "📋 **Ziele:** Noch keine Ziele vorhanden. Erstelle eins mit z. B. 'erstelle Ziel Projekt X abschließen'."
        lines = ["📋 **Deine Ziele & Meilensteine:**", ""]
        for g in goals:
            icon = "✅" if g.get("status") == "completed" else "🎯"
            lines.append(f"{icon} **{g['title']}** (`{g['id']}`) — {g.get('status')}")
            for ms in g.get("milestones", []):
                ms_icon = "✅" if ms.get("status") == "completed" else "⬜"
                lines.append(f"   {ms_icon} {ms['title']} (`{ms['id']}`)")
            lines.append("")
        return "\n".join(lines).strip()

    if action == "create_goal":
        title = cmd.get("title", "").strip()
        if not title:
            return "❌ Bitte gib einen Ziel-Titel an, z. B. 'erstelle Ziel X'."
        goal = create_goal(title)
        return f"✅ **Ziel erstellt:** {goal['title']}\n🆔 `{goal['id']}`\n\nFüge Meilensteine hinzu mit: 'Milestone zu {goal['title']}: Schritt 1'"

    if action == "add_milestone":
        goal = _find_goal_by_ref(cmd.get("goal_ref", ""))
        if not goal:
            return f"❌ Ziel '{cmd.get('goal_ref')}' nicht gefunden. Nutze 'zeige Ziele' für die Liste."
        ms = add_milestone(goal["id"], cmd.get("title", ""))
        if not ms:
            return "❌ Konnte Meilenstein nicht hinzufügen."
        return f"✅ **Meilenstein hinzugefügt** zu '{goal['title']}':\n⬜ {ms['title']} (`{ms['id']}`)"

    if action == "complete":
        ref = cmd.get("ref", "")
        # Zuerst Milestone suchen (in allen Goals)
        for g in list_goals():
            ms = _find_milestone(g, ref)
            if ms and ms.get("status") == "pending":
                complete_milestone(g["id"], ms["id"])
                return f"✅ **Meilenstein abgeschlossen:** {ms['title']} (in '{g['title']}')"
        # Dann Goal
        goal = _find_goal_by_ref(ref)
        if goal and goal.get("status") == "active":
            complete_goal(goal["id"])
            return f"✅ **Ziel abgeschlossen:** {goal['title']}"
        return f"❌ Nichts Passendes zum Abschluss gefunden für: '{ref}'. Nutze 'zeige Ziele'."

    if action == "delete":
        goal = _find_goal_by_ref(cmd.get("ref", ""))
        if goal and delete_goal(goal["id"]):
            return f"🗑️ **Ziel gelöscht:** {goal['title']}"
        return f"❌ Ziel nicht gefunden für: '{cmd.get('ref')}'."

    # Unbekannter Goal-Text → Hinweis
    return (
        "🎯 **Goal-Modus:** Ich verstehe:\n"
        "- 'erstelle Ziel <Titel>'\n"
        "- 'Milestone zu <Ziel>: <Titel>'\n"
        "- 'abschließen <Titel oder ID>'\n"
        "- 'zeige Ziele'\n"
        "- 'lösche Ziel <Titel>'"
    )
