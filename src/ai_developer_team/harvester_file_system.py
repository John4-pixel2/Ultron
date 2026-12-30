import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List


@dataclass
class HarvesterFileIntelligenceResult:
    """Result of a file intelligence harvesting operation."""

    file_id: str
    file_name: str
    file_hash: str
    intelligence_score: float
    harvest_method: str
    pattern_matches: List[str]
    metadata_tags: List[str]
    harvest_time: str

    def to_dict(self):
        return asdict(self)


class HarvesterFileIntelligence:
    """
    A system for harvesting intelligence from file metadata and patterns.
    """

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.db_path = project_root / ".mission_data" / "harvester_db.json"
        self._initialize_db()

    def _initialize_db(self):
        """Initialize the harvester database if it doesn't exist."""
        self.db_path.parent.mkdir(exist_ok=True)
        if not self.db_path.exists():
            with open(self.db_path, "w") as f:
                json.dump(
                    {"harvested_files": {}, "statistics": {"total_harvested": 0}},
                    f,
                    indent=2,
                )

    def harvest_document(
        self, file_id: str, file_info: Dict[str, Any]
    ) -> HarvesterFileIntelligenceResult:
        """
        Harvests intelligence from a document's metadata and content hash.
        """
        file_path = self.project_root / file_info["file_path"]

        # 1. Generate Hash
        file_hash = self._generate_file_hash(file_path)

        # 2. Pattern Matching on Filename
        pattern_matches = self._match_filename_patterns(file_info["name"])

        # 3. Metadata Tagging
        metadata_tags = self._generate_metadata_tags(file_info, pattern_matches)

        # 4. Intelligence Scoring
        intelligence_score = self._calculate_intelligence_score(
            file_info, pattern_matches
        )

        result = HarvesterFileIntelligenceResult(
            file_id=file_id,
            file_name=file_info["name"],
            file_hash=file_hash,
            intelligence_score=intelligence_score,
            harvest_method="Hash & Pattern Intelligence",
            pattern_matches=list(pattern_matches.keys()),
            metadata_tags=metadata_tags,
            harvest_time=datetime.now().isoformat(),
        )

        self._update_db(result)
        return result

    def _generate_file_hash(self, file_path: Path) -> str:
        """Generates a SHA-256 hash of the file content."""
        hasher = hashlib.sha256()
        try:
            with open(file_path, "rb") as f:
                while chunk := f.read(8192):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except FileNotFoundError:
            return "file_not_found"

    def _match_filename_patterns(self, filename: str) -> Dict[str, str]:
        """Matches filename against predefined patterns."""
        patterns = {
            "cloud_computing": r"\b(cloud|aws|azure|gcp)\b",
            "engineering": r"\b(engineer|dev|software)\b",
            "pdf_document": r"\.pdf$",
            "data_related": r"\b(data|csv|json|report)\b",
        }

        matches = {}
        for name, pattern in patterns.items():
            if re.search(pattern, filename, re.IGNORECASE):
                matches[name] = "filename_pattern"
        return matches

    def _generate_metadata_tags(
        self, file_info: Dict[str, Any], patterns: Dict[str, str]
    ) -> List[str]:
        """Generates tags from file metadata and patterns."""
        tags = list(patterns.keys())

        # Add tags based on MIME type
        mime_type = file_info.get("mime_type", "")
        if "pdf" in mime_type:
            tags.append("pdf")
        elif "json" in mime_type:
            tags.append("json")
        elif "csv" in mime_type:
            tags.append("csv")

        return list(set(tags))

    def _calculate_intelligence_score(
        self, file_info: Dict[str, Any], patterns: Dict[str, str]
    ) -> float:
        """Calculates a score based on metadata and patterns."""
        score = 0.3  # Base score for any file

        # Bonus for patterns
        score += len(patterns) * 0.1

        # Bonus for file type
        if file_info.get("mime_type") in [
            "application/pdf",
            "application/json",
            "text/csv",
        ]:
            score += 0.2

        # Bonus for descriptive filename
        if len(file_info["name"]) > 20:
            score += 0.1

        return min(score, 1.0)

    def _update_db(self, result: HarvesterFileIntelligenceResult):
        """Updates the harvester database with the new result."""
        with open(self.db_path, "r+") as f:
            db_data = json.load(f)
            db_data["harvested_files"][result.file_id] = result.to_dict()
            db_data["statistics"]["total_harvested"] = len(db_data["harvested_files"])

            # Update pattern stats
            if "top_patterns" not in db_data["statistics"]:
                db_data["statistics"]["top_patterns"] = {}

            for pattern in result.pattern_matches:
                db_data["statistics"]["top_patterns"][pattern] = (
                    db_data["statistics"]["top_patterns"].get(pattern, 0) + 1
                )

            f.seek(0)
            json.dump(db_data, f, indent=2)
            f.truncate()

    def get_harvest_statistics(self) -> Dict[str, Any]:
        """Retrieves statistics from the harvester database."""
        with open(self.db_path, "r") as f:
            db_data = json.load(f)

        stats = db_data.get("statistics", {})
        top_patterns = sorted(
            stats.get("top_patterns", {}).items(),
            key=lambda item: item[1],
            reverse=True,
        )

        return {
            "total_harvested": stats.get("total_harvested", 0),
            "top_patterns": top_patterns,
        }
