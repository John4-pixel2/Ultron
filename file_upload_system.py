#!/usr/bin/env python3
"""
File Upload System for AI Banking Supervisor.

Provides secure file upload capabilities with AI analysis integration.
"""

import hashlib
import json
import mimetypes
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import streamlit as st


@dataclass
class UploadedFile:
    """Represents an uploaded file with metadata."""

    name: str
    content: bytes
    mime_type: str
    size: int
    upload_time: datetime
    file_hash: str
    user_id: str


class FileUploadSystem:
    """Secure file upload system with AI analysis capabilities."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.upload_dir = project_root / "uploads"
        self.metadata_file = project_root / ".mission_data" / "file_metadata.json"

        self._initialize_system()

    def _initialize_system(self):
        """Initialize upload directories and metadata."""
        self.upload_dir.mkdir(exist_ok=True)
        self.metadata_file.parent.mkdir(exist_ok=True)

        if not self.metadata_file.exists():
            initial_metadata = {
                "uploads": [],
                "total_files": 0,
                "total_size": 0,
                "allowed_types": [
                    "application/pdf",
                    "text/plain",
                    "application/json",
                    "text/csv",
                    "application/vnd.ms-excel",
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                ],
                "max_file_size": 50 * 1024 * 1024,  # 50MB
                "created_at": datetime.now().isoformat(),
            }
            with open(self.metadata_file, "w") as f:
                json.dump(initial_metadata, f, indent=2)

    def _get_file_hash(self, content: bytes) -> str:
        """Generate SHA-256 hash of file content."""
        return hashlib.sha256(content).hexdigest()

    def _validate_file(self, file_content: bytes, filename: str) -> tuple[bool, str]:
        """Validate uploaded file."""
        # Check file size
        metadata = self._load_metadata()
        if len(file_content) > metadata["max_file_size"]:
            return (
                False,
                f"File size exceeds {metadata['max_file_size'] // (1024*1024)}MB limit",
            )

        # Check file type
        mime_type, _ = mimetypes.guess_type(filename)
        if mime_type not in metadata["allowed_types"]:
            return False, f"File type {mime_type} not allowed"

        return True, "File validation passed"

    def _load_metadata(self) -> Dict[str, Any]:
        """Load file metadata."""
        with open(self.metadata_file, "r") as f:
            return json.load(f)

    def _save_metadata(self, metadata: Dict[str, Any]):
        """Save file metadata."""
        with open(self.metadata_file, "w") as f:
            json.dump(metadata, f, indent=2)

    def upload_file(
        self, file_content: bytes, filename: str, user_id: str = "default"
    ) -> tuple[bool, str, Optional[str]]:
        """
        Upload and process a file.

        Returns:
            (success, message, file_id)
        """
        # Validate file
        is_valid, message = self._validate_file(file_content, filename)
        if not is_valid:
            return False, message, None

        # Generate file metadata
        file_hash = self._get_file_hash(file_content)
        mime_type, _ = mimetypes.guess_type(filename)
        upload_time = datetime.now()

        # Create unique file ID
        file_id = f"{upload_time.strftime('%Y%m%d_%H%M%S')}_{filename}"

        # Save file
        file_path = self.upload_dir / file_id
        with open(file_path, "wb") as f:
            f.write(file_content)

        # Create file record
        uploaded_file = UploadedFile(
            name=filename,
            content=file_content,
            mime_type=mime_type,
            size=len(file_content),
            upload_time=upload_time,
            file_hash=file_hash,
            user_id=user_id,
        )

        # Update metadata
        metadata = self._load_metadata()
        file_record = {
            "file_id": file_id,
            "name": filename,
            "mime_type": mime_type,
            "size": len(file_content),
            "upload_time": upload_time.isoformat(),
            "file_hash": file_hash,
            "user_id": user_id,
            "file_path": str(file_path),
        }
        metadata["uploads"].append(file_record)
        metadata["total_files"] += 1
        metadata["total_size"] += len(file_content)
        metadata["last_updated"] = datetime.now().isoformat()

        self._save_metadata(metadata)

        return True, f"File '{filename}' uploaded successfully", file_id

    def get_file_info(self, file_id: str) -> Optional[Dict[str, Any]]:
        """Get information about an uploaded file."""
        metadata = self._load_metadata()
        for upload in metadata["uploads"]:
            if upload["file_id"] == file_id:
                return upload
        return None

    def list_user_files(self, user_id: str = "default") -> List[Dict[str, Any]]:
        """List all files uploaded by a user."""
        metadata = self._load_metadata()
        return [
            upload for upload in metadata["uploads"] if upload["user_id"] == user_id
        ]

    def delete_file(self, file_id: str, user_id: str = "default") -> tuple[bool, str]:
        """Delete an uploaded file."""
        metadata = self._load_metadata()

        # Find file
        file_record = None
        for i, upload in enumerate(metadata["uploads"]):
            if upload["file_id"] == file_id and upload["user_id"] == user_id:
                file_record = upload
                break

        if not file_record:
            return False, "File not found"

        # Delete physical file
        file_path = Path(file_record["file_path"])
        if file_path.exists():
            file_path.unlink()

        # Update metadata
        metadata["uploads"] = [
            u for u in metadata["uploads"] if u["file_id"] != file_id
        ]
        metadata["total_files"] -= 1
        metadata["total_size"] -= file_record["size"]
        metadata["last_updated"] = datetime.now().isoformat()

        self._save_metadata(metadata)

        return True, f"File '{file_record['name']}' deleted successfully"

    def get_system_stats(self) -> Dict[str, Any]:
        """Get system statistics."""
        metadata = self._load_metadata()
        return {
            "total_files": metadata["total_files"],
            "total_size_mb": round(metadata["total_size"] / (1024 * 1024), 2),
            "last_updated": metadata.get("last_updated", metadata["created_at"]),
            "allowed_types": metadata["allowed_types"],
            "max_file_size_mb": metadata["max_file_size"] // (1024 * 1024),
        }


# Streamlit integration
def render_file_upload_interface():
    """Render Streamlit file upload interface."""
    st.title("📁 File Upload System")
    st.markdown("Upload files for AI analysis and processing")

    # Initialize system
    upload_system = FileUploadSystem(Path("."))

    # Show system stats
    stats = upload_system.get_system_stats()
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Files", stats["total_files"])
    with col2:
        st.metric("Total Size", f"{stats['total_size_mb']} MB")
    with col3:
        st.metric("Max File Size", f"{stats['max_file_size_mb']} MB")

    # File upload section
    st.header("Upload New File")
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["pdf", "txt", "json", "csv", "xls", "xlsx"],
        help=f"Allowed types: {', '.join(stats['allowed_types'])}",
    )

    if uploaded_file is not None:
        # File info
        st.write(f"**File:** {uploaded_file.name}")
        st.write(f"**Size:** {uploaded_file.size / 1024:.2f} KB")
        st.write(f"**Type:** {uploaded_file.type}")

        # Upload button
        if st.button("Upload File", type="primary"):
            with st.spinner("Uploading file..."):
                file_content = uploaded_file.read()
                success, message, file_id = upload_system.upload_file(
                    file_content, uploaded_file.name, "streamlit_user"
                )

                if success:
                    st.success(message)
                    st.info(f"File ID: {file_id}")

                    # Offer immediate analysis
                    if st.button(
                        f"🔍 Analyze {uploaded_file.name}", key=f"analyze_{file_id}"
                    ):
                        with st.spinner("Analyzing document..."):
                            try:
                                # Import here to avoid circular imports
                                import sys

                                sys.path.append(".")
                                from harvester_file_system import HarvesterManager

                                assistant = HarvesterManager(Path("."))
                                result = assistant.process_uploaded_file(file_id)

                                # Show analysis results
                                st.success("🌾 Harvest Intelligence Complete!")

                                # Manager Summary
                                st.subheader("📊 Harvester Summary")
                                st.markdown(result["manager_summary"])

                                # Pattern Matches
                                if result["harvested"].pattern_matches:
                                    st.subheader("🔍 Pattern Matches")
                                    for pattern in result["harvested"].pattern_matches:
                                        st.write(f"• {pattern}")

                                # Intelligence Tags
                                if result["harvested"].metadata_tags:
                                    st.subheader("🏷️ Intelligence Tags")
                                    tags_html = " ".join(
                                        [
                                            f'<span style="background-color: #e0e7ff; color: #3730a3; padding: 4px 8px; border-radius: 12px; margin: 2px;">#{tag}</span>'
                                            for tag in result["harvested"].metadata_tags
                                        ]
                                    )
                                    st.markdown(tags_html, unsafe_allow_html=True)

                                # Intelligence Actions
                                if result["intelligence_actions"]:
                                    st.subheader("🎯 Intelligence Actions")
                                    for action in result["intelligence_actions"]:
                                        st.info(f"• {action}")

                                # Intelligence Score
                                st.subheader("📈 Intelligence Score")
                                st.progress(result["harvested"].intelligence_score)
                                st.write(
                                    f"Intelligence: {result['harvested'].intelligence_score:.1%}"
                                )
                                st.write(
                                    f"File Hash: `{result['harvested'].file_hash[:16]}...`"
                                )

                            except Exception as e:
                                st.error(f"Harvest intelligence failed: {str(e)}")
                                st.info(
                                    "The file is uploaded and available. Basic hash-based analysis can be performed manually."
                                )
                else:
                    st.error(message)

    # File list section
    st.header("Your Files")
    user_files = upload_system.list_user_files("streamlit_user")

    if user_files:
        for file_record in reversed(user_files[-10:]):  # Show last 10 files
            with st.expander(f"📄 {file_record['name']}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Size:** {file_record['size'] / 1024:.2f} KB")
                    st.write(f"**Type:** {file_record['mime_type']}")
                    st.write(f"**Uploaded:** {file_record['upload_time']}")
                with col2:
                    st.write(f"**File ID:** `{file_record['file_id']}`")
                    st.write(f"**Hash:** `{file_record['file_hash'][:16]}...`")

                if st.button(
                    f"Delete {file_record['name']}",
                    key=f"delete_{file_record['file_id']}",
                ):
                    success, message = upload_system.delete_file(
                        file_record["file_id"], "streamlit_user"
                    )
                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
    else:
        st.info("No files uploaded yet")


if __name__ == "__main__":
    render_file_upload_interface()
