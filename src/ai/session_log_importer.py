"""
Session Log Importer — SESSION_LOG_*.md → goals.json

Parst Tages-Meilensteine aus Session-Logs und legt sie als
Goals + Milestones im goals_manager an (idempotent — kein Duplikat
bei erneutem Lauf).

Usage:
    python -m src.ai.session_log_importer [--dry-run]
"""
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai import goals_manager


def _find_session_logs() -> List[Path]:
    return sorted(PROJECT_ROOT.glob("SESSION_LOG_*.md"))


def _extract_date(path: Path) -> str:
    m = re.search(r"(\d{4}-\d{2}-\d{2})", path.name)
    return m.group(1) if m else datetime.now().strftime("%Y-%m-%d")


def _parse_section(text: str, heading: str) -> List[str]:
    """Extrahiert Bullet-Items unter einer '## Heading'-Sektion."""
    pattern = rf"##\s+{re.escape(heading)}[^\n]*\n(.*?)(?=\n##\s|\Z)"
    m = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    if not m:
        return []
    items = []
    for line in m.group(1).splitlines():
        line = line.strip()
        # Markdown bullets: -, *, numbered
        bm = re.match(r"^(?:[-*]|\d+[.)])\s+(.+)", line)
        if bm:
            item = bm.group(1).strip()
            # Strip markdown bold/emoji prefixes, keep core text
            item = re.sub(r"^[✅❌⚠️🔧🧠👁️📊🔍🚀⏸️🗑️🎯📋]+\s*", "", item)
            item = re.sub(r"\*\*(.+?)\*\*", r"\1", item)
            if item and len(item) > 3:
                items.append(item[:120])
    return items


def _goal_exists(title: str) -> Optional[Dict[str, Any]]:
    for g in goals_manager.list_goals():
        if g.get("title") == title:
            return g
    return None


def _milestone_exists(goal: Dict[str, Any], title: str) -> bool:
    for ms in goal.get("milestones", []):
        if ms.get("title") == title:
            return True
    return False


def import_session_log(path: Path, dry_run: bool = False) -> Dict[str, Any]:
    """Importiert einen SESSION_LOG in goals.json. Gibt Statistik zurück."""
    text = path.read_text(encoding="utf-8", errors="replace")
    date = _extract_date(path)
    goal_title = f"Session {date}"

    completed = _parse_section(text, "Completed Milestones")
    gaps = _parse_section(text, "Known Gaps")
    # Fallback: numbered items under '## Completed' or first '## ' section
    if not completed:
        completed = _parse_section(text, "Completed")

    stats = {"goal": goal_title, "completed_added": 0, "gaps_added": 0, "skipped": 0}

    if dry_run:
        stats["completed_found"] = len(completed)
        stats["gaps_found"] = len(gaps)
        return stats

    goal = _goal_exists(goal_title)
    if not goal:
        goal = goals_manager.create_goal(
            title=goal_title,
            description=f"Auto-imported from {path.name}",
        )

    # Completed milestones → als completed markieren
    for item in completed:
        if _milestone_exists(goal, item):
            stats["skipped"] += 1
            continue
        ms = goals_manager.add_milestone(goal["id"], f"✅ {item}")
        if ms:
            goals_manager.complete_milestone(goal["id"], ms["id"])
            stats["completed_added"] += 1

    # Known Gaps → pending milestones (nächste Schritte)
    for item in gaps:
        clean = re.sub(r"^[-–—]\s*", "", item).strip()
        if not clean or _milestone_exists(goal, f"⬜ {clean}") or _milestone_exists(goal, clean):
            stats["skipped"] += 1
            continue
        goals_manager.add_milestone(goal["id"], f"⬜ {clean}")
        stats["gaps_added"] += 1

    return stats


def import_all(dry_run: bool = False) -> List[Dict[str, Any]]:
    results = []
    for log in _find_session_logs():
        try:
            results.append(import_session_log(log, dry_run=dry_run))
        except Exception as e:
            results.append({"goal": log.name, "error": str(e)})
    return results


def main():
    dry = "--dry-run" in sys.argv
    results = import_all(dry_run=dry)
    for r in results:
        if "error" in r:
            print(f"❌ {r['goal']}: {r['error']}")
        elif dry:
            print(f"🔍 {r['goal']}: {r.get('completed_found',0)} done, {r.get('gaps_found',0)} gaps")
        else:
            print(f"✅ {r['goal']}: +{r['completed_added']} done, +{r['gaps_added']} next-steps, {r['skipped']} skipped")


if __name__ == "__main__":
    main()
