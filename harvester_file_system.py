#!/usr/bin/env python3
"""
Harvester File System - Simple Hash-Based Document Intelligence.

Focuses on metadata, patterns, and hash-based analysis without content extraction.
"""

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class HarvestedDocument:
    """Represents a harvested document with hash-based intelligence."""

    file_id: str
    file_name: str
    file_hash: str
    file_size: int
    mime_type: str
    upload_time: str
    pattern_matches: List[str]
    intelligence_score: float
    harvest_method: str
    metadata_tags: List[str]


class HarvesterFileIntelligence:
    """Harvester-style file intelligence system."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.harvest_db = project_root / ".mission_data" / "harvested_files.json"
        self.pattern_library = project_root / ".mission_data" / "harvest_patterns.json"

        self._initialize_system()

    def _initialize_system(self):
        """Initialize harvester system."""
        self.harvest_db.parent.mkdir(exist_ok=True)

        if not self.harvest_db.exists():
            initial_data = {
                "harvested_files": [],
                "total_harvested": 0,
                "last_harvest": None,
                "patterns_detected": {},
                "created_at": datetime.now().isoformat(),
            }
            with open(self.harvest_db, "w") as f:
                json.dump(initial_data, f, indent=2)

        self._initialize_patterns()

    def _initialize_patterns(self):
        """Initialize pattern library."""
        if not self.pattern_library.exists():
            patterns = {
                "technical_patterns": [
                    {"pattern": r"cloud", "tag": "cloud_computing", "weight": 0.8},
                    {"pattern": r"engineer", "tag": "engineering", "weight": 0.7},
                    {"pattern": r"api", "tag": "api_design", "weight": 0.9},
                    {"pattern": r"system", "tag": "system_architecture", "weight": 0.6},
                    {
                        "pattern": r"devops|kubernetes|docker",
                        "tag": "devops",
                        "weight": 0.8,
                    },
                    {
                        "pattern": r"security|auth|encryption",
                        "tag": "security",
                        "weight": 0.9,
                    },
                ],
                "business_patterns": [
                    {
                        "pattern": r"report|analysis",
                        "tag": "business_intelligence",
                        "weight": 0.7,
                    },
                    {
                        "pattern": r"strategy|plan",
                        "tag": "strategic_planning",
                        "weight": 0.8,
                    },
                    {
                        "pattern": r"budget|financial|revenue",
                        "tag": "financial",
                        "weight": 0.8,
                    },
                    {
                        "pattern": r"proposal|contract",
                        "tag": "legal_contract",
                        "weight": 0.7,
                    },
                ],
                "file_patterns": [
                    {"pattern": r"\.pdf$", "tag": "pdf_document", "weight": 0.5},
                    {"pattern": r"\.xlsx?|\.csv$", "tag": "spreadsheet", "weight": 0.6},
                    {"pattern": r"\.json$", "tag": "structured_data", "weight": 0.7},
                    {"pattern": r"\.txt|\.md$", "tag": "text_document", "weight": 0.4},
                ],
                "risk_patterns": [
                    {
                        "pattern": r"confidential|secret|private",
                        "tag": "sensitive_data",
                        "weight": 1.0,
                    },
                    {
                        "pattern": r"critical|urgent|important",
                        "tag": "high_priority",
                        "weight": 0.8,
                    },
                    {
                        "pattern": r"vulnerability|exploit|breach",
                        "tag": "security_risk",
                        "weight": 1.0,
                    },
                ],
            }
            with open(self.pattern_library, "w") as f:
                json.dump(patterns, f, indent=2)

    def _generate_file_hash(self, file_path: Path) -> str:
        """Generate SHA-256 hash of file."""
        hash_sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()

    def _match_patterns(self, text: str) -> List[Tuple[str, float, str]]:
        """Match text against pattern library."""
        with open(self.pattern_library, "r") as f:
            patterns = json.load(f)

        matches = []
        text_lower = text.lower()

        for category, pattern_list in patterns.items():
            for pattern_info in pattern_list:
                pattern = pattern_info["pattern"]
                tag = pattern_info["tag"]
                weight = pattern_info["weight"]

                if re.search(pattern, text_lower, re.IGNORECASE):
                    matches.append((tag, weight, category))

        return matches

    def _calculate_intelligence_score(
        self, pattern_matches: List[Tuple[str, float, str]], file_size: int
    ) -> float:
        """Calculate intelligence score based on patterns and file characteristics."""
        if not pattern_matches:
            return 0.1  # Base score for any file

        # Weight by pattern matches
        pattern_score = sum(weight for _, weight, _ in pattern_matches) / len(
            pattern_matches
        )

        # Size factor (medium files get higher scores)
        size_kb = file_size / 1024
        if 100 <= size_kb <= 10000:  # 100KB to 10MB
            size_factor = 1.0
        elif size_kb < 100:
            size_factor = 0.7
        else:
            size_factor = 0.8

        # Pattern diversity factor
        categories = set(category for _, _, category in pattern_matches)
        diversity_factor = min(len(categories) / 3, 1.0)

        # Calculate final score
        intelligence_score = (
            pattern_score * 0.6 + size_factor * 0.2 + diversity_factor * 0.2
        )

        return min(intelligence_score, 1.0)

    def harvest_document(
        self, file_id: str, file_info: Dict[str, Any]
    ) -> HarvestedDocument:
        """Harvest intelligence from document using hash and patterns."""
        print(f"🌾 Harvesting document: {file_info['name']}")

        # Generate file hash
        file_path = Path(file_info["file_path"])
        file_hash = self._generate_file_hash(file_path)

        # Pattern matching on filename and metadata
        analysis_text = f"{file_info['name']} {file_info['mime_type']} {file_id}"
        pattern_matches = self._match_patterns(analysis_text)

        # Extract tags from pattern matches
        metadata_tags = [tag for tag, _, _ in pattern_matches]
        pattern_descriptions = [
            f"{tag} ({category})" for tag, _, category in pattern_matches
        ]

        # Calculate intelligence score
        intelligence_score = self._calculate_intelligence_score(
            pattern_matches, file_info["size"]
        )

        # Create harvested document
        harvested = HarvestedDocument(
            file_id=file_id,
            file_name=file_info["name"],
            file_hash=file_hash,
            file_size=file_info["size"],
            mime_type=file_info["mime_type"],
            upload_time=file_info["upload_time"],
            pattern_matches=pattern_descriptions,
            intelligence_score=intelligence_score,
            harvest_method="Hash & Pattern Intelligence",
            metadata_tags=metadata_tags,
        )

        # Save to harvest database
        self._save_harvest(harvested)

        return harvested

    def _save_harvest(self, harvested: HarvestedDocument):
        """Save harvested document to database."""
        # Load existing data
        with open(self.harvest_db, "r") as f:
            data = json.load(f)

        # Add new harvest
        harvest_record = {
            "file_id": harvested.file_id,
            "file_name": harvested.file_name,
            "file_hash": harvested.file_hash,
            "file_size": harvested.file_size,
            "mime_type": harvested.mime_type,
            "upload_time": harvested.upload_time,
            "pattern_matches": harvested.pattern_matches,
            "intelligence_score": harvested.intelligence_score,
            "harvest_method": harvested.harvest_method,
            "metadata_tags": harvested.metadata_tags,
            "harvested_at": datetime.now().isoformat(),
        }

        data["harvested_files"].append(harvest_record)
        data["total_harvested"] += 1
        data["last_harvest"] = datetime.now().isoformat()

        # Update pattern statistics
        for tag in harvested.metadata_tags:
            if tag not in data["patterns_detected"]:
                data["patterns_detected"][tag] = 0
            data["patterns_detected"][tag] += 1

        # Save updated data
        with open(self.harvest_db, "w") as f:
            json.dump(data, f, indent=2)

    def get_harvested_file(self, file_id: str) -> Optional[Dict[str, Any]]:
        """Get harvested file information."""
        with open(self.harvest_db, "r") as f:
            data = json.load(f)

        for file_record in data["harvested_files"]:
            if file_record["file_id"] == file_id:
                return file_record
        return None

    def get_harvest_statistics(self) -> Dict[str, Any]:
        """Get harvesting statistics."""
        with open(self.harvest_db, "r") as f:
            data = json.load(f)

        return {
            "total_harvested": data["total_harvested"],
            "last_harvest": data["last_harvest"],
            "patterns_detected": data["patterns_detected"],
            "top_patterns": sorted(
                data["patterns_detected"].items(), key=lambda x: x[1], reverse=True
            )[:10],
        }

    def search_by_pattern(self, tag: str) -> List[Dict[str, Any]]:
        """Search for files by pattern tag."""
        with open(self.harvest_db, "r") as f:
            data = json.load(f)

        matching_files = []
        for file_record in data["harvested_files"]:
            if tag in file_record["metadata_tags"]:
                matching_files.append(file_record)

        return matching_files

    def get_intelligent_files(self, min_score: float = 0.5) -> List[Dict[str, Any]]:
        """Get files with intelligence score above threshold."""
        with open(self.harvest_db, "r") as f:
            data = json.load(f)

        intelligent_files = [
            file_record
            for file_record in data["harvested_files"]
            if file_record["intelligence_score"] >= min_score
        ]

        # Sort by intelligence score
        intelligent_files.sort(key=lambda x: x["intelligence_score"], reverse=True)

        return intelligent_files


# Harvester Manager Assistant
class HarvesterManager:
    """Manager Assistant for Harvester File System."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.harvester = HarvesterFileIntelligence(project_root)

    def process_uploaded_file(self, file_id: str) -> Dict[str, Any]:
        """Process uploaded file with harvester intelligence."""
        # Get file info from upload system
        from file_upload_system import FileUploadSystem

        upload_system = FileUploadSystem(self.project_root)
        file_info = upload_system.get_file_info(file_id)

        if not file_info:
            raise ValueError(f"File {file_id} not found")

        # Harvest intelligence
        harvested = self.harvester.harvest_document(file_id, file_info)

        # Generate manager summary
        manager_summary = self._generate_harvest_summary(harvested)

        return {
            "file_info": file_info,
            "harvested": harvested,
            "manager_summary": manager_summary,
            "intelligence_actions": self._suggest_intelligence_actions(harvested),
        }

    def _generate_harvest_summary(self, harvested: HarvestedDocument) -> str:
        """Generate harvest summary for manager."""
        summary = f"🌾 Harvester Intelligence Summary\n\n"
        summary += f"**File:** {harvested.file_name}\n"
        summary += f"**Hash:** {harvested.file_hash[:16]}...\n"
        summary += f"**Intelligence Score:** {harvested.intelligence_score:.1%}\n"
        summary += f"**Method:** {harvested.harvest_method}\n"
        summary += f"**Harvested:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"

        if harvested.pattern_matches:
            summary += f"**Patterns Detected:**\n"
            for pattern in harvested.pattern_matches:
                summary += f"• {pattern}\n"
            summary += "\n"

        if harvested.metadata_tags:
            summary += f"**Intelligence Tags:**\n"
            for tag in harvested.metadata_tags:
                summary += f"#{tag} "
            summary += "\n\n"

        return summary

    def _suggest_intelligence_actions(self, harvested: HarvestedDocument) -> List[str]:
        """Suggest actions based on harvested intelligence."""
        actions = []

        # High intelligence actions
        if harvested.intelligence_score >= 0.7:
            actions.append("🧠 High intelligence file - prioritize for review")

        # Tag-based actions
        if "cloud_computing" in harvested.metadata_tags:
            actions.append("☁️ Cloud-related - forward to cloud architecture team")

        if "engineering" in harvested.metadata_tags:
            actions.append("🔧 Engineering content - technical review required")

        if "security" in harvested.metadata_tags:
            actions.append("🔐 Security content - urgent security team review")

        if "financial" in harvested.metadata_tags:
            actions.append("💰 Financial content - finance team review")

        # General actions
        actions.append("📊 Store in intelligent file database")
        actions.append("🔍 Use hash for duplicate detection")
        actions.append("📈 Track intelligence patterns over time")

        return actions
