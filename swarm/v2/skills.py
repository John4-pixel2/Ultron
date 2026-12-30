"""Skill-Registry: liest versionierte ``SKILL.md``-Dateien (read-only)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SKILL_ROOTS: Sequence[str] = (".agents/skills", "paperclip/skills")


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def _parse_frontmatter(text: str) -> Dict[str, str]:
    """Minimaler YAML-Frontmatter-Parser fuer die genutzten Felder.

    Unterstuetzt ``key: value`` sowie eine Ebene verschachtelter
    ``metadata:``-Eintraege. Absichtlich abhaengigkeitsfrei und tolerant.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        return {}
    data: Dict[str, str] = {}
    in_metadata = False
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indented = raw[:1].isspace()
        if not indented and ":" in raw:
            key, _, value = raw.partition(":")
            key = key.strip()
            value = value.strip()
            in_metadata = key == "metadata" and not value
            if value:
                data[key] = _unquote(value)
        elif indented and in_metadata and ":" in raw:
            key, _, value = raw.strip().partition(":")
            data[f"metadata.{key.strip()}"] = _unquote(value)
    return data


def parse_skill_file(path: Path, project_root: Optional[Path] = None) -> Dict[str, Any]:
    path = Path(path)
    root = Path(project_root or PROJECT_ROOT)
    text = path.read_text(encoding="utf-8", errors="replace")
    meta = _parse_frontmatter(text)
    fallback_name = path.parent.name
    heading = ""
    for line in text.splitlines():
        if line.startswith("# "):
            heading = line[2:].strip()
            break
    name = meta.get("name") or heading or fallback_name
    try:
        rel_path = path.relative_to(root).as_posix()
    except ValueError:
        rel_path = path.as_posix()
    stat = path.stat()
    return {
        "id": name,
        "name": name,
        "description": meta.get("description", ""),
        "version": meta.get("metadata.version") or meta.get("version") or "",
        "author": meta.get("metadata.author") or meta.get("author") or "",
        "path": rel_path,
        "size_bytes": stat.st_size,
        "mtime": stat.st_mtime,
    }


def discover_skills(
    project_root: Optional[Path] = None,
    roots: Optional[Sequence[str]] = None,
) -> List[Dict[str, Any]]:
    root = Path(project_root or PROJECT_ROOT)
    base_roots = list(roots) if roots is not None else list(DEFAULT_SKILL_ROOTS)
    found: List[Dict[str, Any]] = []
    seen_paths = set()
    for rel_root in base_roots:
        directory = (root / rel_root).resolve()
        if not directory.is_dir():
            continue
        for skill_file in sorted(directory.rglob("SKILL.md")):
            if not skill_file.is_file():
                continue
            try:
                resolved = skill_file.resolve()
            except OSError:
                continue
            if resolved in seen_paths:
                continue
            seen_paths.add(resolved)
            try:
                found.append(parse_skill_file(skill_file, project_root=root))
            except OSError:
                continue
    found.sort(key=lambda item: (str(item.get("name", "")).lower(), item.get("path", "")))
    return found


def skills_summary(skills: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    return {
        "count": len(skills),
        "with_description": sum(1 for item in skills if item.get("description")),
        "with_version": sum(1 for item in skills if item.get("version")),
        "names": [item.get("name") for item in skills],
    }
