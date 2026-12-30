"""
Test script for the supervisor update system.
This script tests both the update checking and application functionality.
"""

import http.server
import json
import os
import shutil
import socketserver
import sys
import tempfile
import threading
import time
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
TEST_VERSION = "1.0.0"
TEST_UPDATE_VERSION = "1.1.0"
TEST_UPDATE_DATA = {
    "version": TEST_UPDATE_VERSION,
    "changelog": "Test update with new features",
    "download_url": "http://localhost:8000/update.zip",
}


class MockUpdateRequestHandler(http.server.BaseHTTPRequestHandler):
    """Simple HTTP server to mock the update API."""

    def do_GET(self):
        if self.path == "/version":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            self.wfile.write(
                json.dumps(
                    {
                        "version": TEST_UPDATE_VERSION,
                        "changelog": "Test update",
                        "download_url": f"http://{self.server.server_address[0]}:{self.server.server_address[1]}/update.zip",
                    }
                ).encode()
            )
        elif self.path == "/update.zip":
            import io
            import zipfile

            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, "w") as zipf:
                manifest = {
                    "version": TEST_UPDATE_VERSION,
                    "files": ["src/updater.py"],
                    "post_update_script": "post_update.py",
                }
                zipf.writestr("update_manifest.json", json.dumps(manifest))
                zipf.writestr(
                    "post_update.py",
                    'print("Post-update script executed successfully")',
                )
                zipf.writestr("src/updater.py", "# Updated file content")
            self.send_response(200)
            self.send_header("Content-type", "application/zip")
            self.end_headers()
            self.wfile.write(buffer.getvalue())
        else:
            self.send_error(404, "Not Found")


def run_mock_server(port=8000):
    """Start a mock update server in a separate thread."""
    server = socketserver.TCPServer(("", port), MockUpdateRequestHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return (server, thread)


@pytest.fixture(scope="module")
def mock_update_server():
    """Fixture that provides a running mock update server."""
    server, thread = run_mock_server()
    yield server
    server.shutdown()
    thread.join()


def test_update_check(mock_update_server, tmp_path):
    """Test that the update check works correctly."""
    from src.updater import SupervisorUpdater

    version_file = tmp_path / "VERSION"
    version_file.write_text(TEST_VERSION)
    updater = SupervisorUpdater(TEST_VERSION, "http://localhost:8000/version")
    update_info = updater.check_for_updates()
    assert update_info is not None
    assert update_info["version"] == TEST_UPDATE_VERSION


def test_update_download_and_apply(mock_update_server, tmp_path, monkeypatch):
    """Test downloading and applying an update."""
    from src.updater import SupervisorUpdater

    monkeypatch.chdir(tmp_path)
    updater = SupervisorUpdater(TEST_VERSION, "http://localhost:8000/version")
    update_info = {
        "version": TEST_UPDATE_VERSION,
        "changelog": "Test update",
        "download_url": "http://localhost:8000/update.zip",
    }
    assert updater.download_update(update_info) is True
    assert updater.apply_update() is True


def test_update_integration(mock_update_server, tmp_path, monkeypatch):
    """Test the full update flow from the supervisor's perspective."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("supervisor.VERSION", TEST_VERSION)
    monkeypatch.setattr("supervisor.UPDATE_URL", "http://localhost:8000")
    from supervisor import check_for_updates

    result = check_for_updates()
    assert result is True


if __name__ == "__main__":
    import pytest

    sys.exit(pytest.main([__file__] + sys.argv[1:]))
