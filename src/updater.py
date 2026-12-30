"""Supervisor self-update system: version check, download, apply.

Used by supervisor.py via check_and_apply_updates(). The update package is a
zip containing update_manifest.json (version, files, post_update_script) plus
the declared payload files.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from typing import Optional


def _parse_version(version: str) -> tuple:
    """Parse a dotted version string into a comparable tuple."""
    parts = []
    for part in str(version).split("."):
        try:
            parts.append(int(part))
        except ValueError:
            parts.append(0)
    return tuple(parts)


class SupervisorUpdater:
    """Checks for, downloads and applies supervisor updates."""

    def __init__(self, current_version: str, version_url: str, timeout: int = 15):
        self.current_version = current_version
        self.version_url = version_url
        self.timeout = timeout
        self._update_info: Optional[dict] = None
        self._package_path: Optional[Path] = None

    def _get_json(self, url: str) -> dict:
        with urllib.request.urlopen(url, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode())

    def _download(self, url: str, dest: Path) -> Path:
        with urllib.request.urlopen(url, timeout=self.timeout) as resp:
            with open(dest, "wb") as fh:
                shutil.copyfileobj(resp, fh)
        return dest

    def check_for_updates(self) -> Optional[dict]:
        """Return update info dict if a newer version exists, else None."""
        try:
            info = self._get_json(self.version_url)
        except Exception as e:
            print(f"Update check failed: {e}")
            return None
        new_version = info.get("version")
        if not new_version or _parse_version(new_version) <= _parse_version(
            self.current_version
        ):
            return None
        self._update_info = info
        return info

    def download_update(self, update_info: dict) -> bool:
        """Download the update package to a temp file."""
        url = update_info.get("download_url")
        if not url:
            return False
        try:
            fd, tmp_name = tempfile.mkstemp(suffix=".zip")
            import os

            os.close(fd)
            self._package_path = Path(tmp_name)
            self._download(url, self._package_path)
            return True
        except Exception as e:
            print(f"Update download failed: {e}")
            return False

    def apply_update(self) -> bool:
        """Extract package, validate manifest, run post-update script, copy files."""
        if not self._package_path or not self._package_path.exists():
            return False
        try:
            with tempfile.TemporaryDirectory() as tmp:
                with zipfile.ZipFile(self._package_path) as zf:
                    zf.extractall(tmp)
                manifest_path = Path(tmp) / "update_manifest.json"
                if not manifest_path.exists():
                    print("Update package missing update_manifest.json")
                    return False
                manifest = json.loads(manifest_path.read_text())
                post_script = manifest.get("post_update_script")
                if post_script:
                    script = Path(tmp) / post_script
                    if script.exists():
                        subprocess.run(
                            [sys.executable, str(script)],
                            cwd=tmp,
                            check=True,
                            capture_output=True,
                        )
                root = Path.cwd()
                for rel in manifest.get("files", []):
                    src = Path(tmp) / rel
                    if src.exists():
                        dst = root / rel
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(src, dst)
                return True
        except Exception as e:
            print(f"Update apply failed: {e}")
            return False


def check_and_apply_updates(current_version: str, update_url: str) -> bool:
    """Check for updates; download+apply if available.

    Args:
        current_version: The running supervisor version string.
        update_url: Base update server URL or direct .../version endpoint.

    Returns:
        True if an update was found, downloaded and applied.
    """
    url = (
        update_url
        if update_url.rstrip("/").endswith("/version")
        else update_url.rstrip("/") + "/version"
    )
    updater = SupervisorUpdater(current_version, url)
    info = updater.check_for_updates()
    if not info:
        return False
    print(f"Update available: {info.get('version')} — {info.get('changelog', '')}")
    if not updater.download_update(info):
        return False
    return updater.apply_update()
