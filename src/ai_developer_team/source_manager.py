import asyncio
from pathlib import Path
from typing import Any, Dict, List

from .harvester_file_system import HarvesterFileIntelligence

# Import harvesters
from .web_harvester import WebHarvester


class SourceManager:
    """
    Manages and delegates tasks to different harvesters based on source type.
    """

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.web_harvester = WebHarvester(project_root)
        self.file_harvester = HarvesterFileIntelligence(project_root)

    async def harvest_source(self, source: str) -> Dict[str, Any]:
        """
        Harvests intelligence from a source, delegating to the appropriate harvester.

        Args:
            source: The source to harvest (can be a URL or a file ID).

        Returns:
            A dictionary containing the harvested intelligence.
        """
        if source.startswith("http://") or source.startswith("https://"):
            # It's a URL, use the Web Harvester
            return await self.web_harvester.harvest_url(source)
        else:
            # Assume it's a file ID, use the File Harvester
            # Note: This part might need adjustment based on how file_metadata.json is managed.
            # For this example, we'll simulate a lookup.
            # In a real scenario, you'd load the metadata and find the file info.

            # This is a simplified version. A real implementation would need to
            # load and search '.mission_data/file_metadata.json'.
            file_info = self._find_file_info(source)
            if not file_info:
                return {
                    "error": "File ID not found.",
                    "source": source,
                    "status": "failed",
                }

            harvested_data = self.file_harvester.harvest_document(source, file_info)
            return (
                harvested_data.to_dict()
            )  # Assuming HarvesterFileIntelligenceResult has a to_dict method

    def _find_file_info(self, file_id: str) -> Dict[str, Any]:
        """
        A placeholder to find file information from the metadata store.
        In a real system, this would involve reading the JSON file.
        """
        # This is a simplified mock for demonstration.
        # You would replace this with actual JSON loading and searching.
        mock_metadata = {
            "uploads": [
                {
                    "file_id": "20260303_184223_Cloud-Engineer (14).pdf",
                    "name": "Cloud-Engineer (14).pdf",
                    "mime_type": "application/pdf",
                    "size": 443347,
                    "file_path": "uploads/20260303_184223_Cloud-Engineer (14).pdf",
                }
            ]
        }
        for upload in mock_metadata.get("uploads", []):
            if upload["file_id"] == file_id:
                return upload
        return None


async def main():
    """Test function for the SourceManager."""
    project_root = Path(__file__).parent.parent.parent
    source_manager = SourceManager(project_root)

    # --- Test Case 1: Harvest a URL ---
    print("--- Harvesting URL ---")
    url_to_harvest = "https://agents.sabrina.dev/"
    url_result = await source_manager.harvest_source(url_to_harvest)

    print(f"Source: {url_result.get('source')}")
    print(f"Title: {url_result.get('title')}")
    print(f"Intelligence Score: {url_result.get('intelligence_score', 0):.1%}")
    print(f"Summary: {url_result.get('summary', 'N/A')[:200]}...")
    print("-" * 20)

    # --- Test Case 2: Harvest a File ID ---
    print("\n--- Harvesting File ID ---")
    # This file_id is from our previous interactions.
    file_id_to_harvest = "20260303_184223_Cloud-Engineer (14).pdf"

    # We need to ensure the file and its metadata are available for the test.
    # In a real run, the file would have been uploaded. Here, we simulate it.
    (project_root / "uploads").mkdir(exist_ok=True)
    simulated_file_path = (
        project_root / "uploads" / "20260303_184223_Cloud-Engineer (14).pdf"
    )
    if not simulated_file_path.exists():
        simulated_file_path.touch()

    file_result = await source_manager.harvest_source(file_id_to_harvest)

    if "error" in file_result:
        print(f"Error: {file_result['error']}")
    else:
        print(f"Source: {file_result.get('file_name')}")
        print(f"Hash: {file_result.get('file_hash', 'N/A')[:16]}...")
        print(f"Intelligence Score: {file_result.get('intelligence_score', 0):.1%}")
        print(f"Tags: {file_result.get('metadata_tags')}")
    print("-" * 20)


if __name__ == "__main__":
    asyncio.run(main())
