"""
pytest conftest.py for Playwright UI tests
Auto-starts Streamlit server before tests
"""

import pytest
import subprocess
import time
import requests
import signal
import os
from pathlib import Path


@pytest.fixture(scope="session")
def streamlit_server():
    """Start Streamlit server for UI tests"""
    project_root = Path(__file__).parent.parent.parent
    
    # Find the correct UI file
    ui_file = project_root / "pages" / "parakeet_style_ui.py"
    if not ui_file.exists():
        ui_file = project_root / "dashboard" / "parakeet_style_ui.py"
    
    if not ui_file.exists():
        raise FileNotFoundError(f"UI file not found at {ui_file}")
    
    print(f"\n🚀 Starting Streamlit server from {ui_file}...")
    
    # Start server in background using venv streamlit
    streamlit_cmd = str(project_root / ".venv" / "bin" / "streamlit")
    proc = subprocess.Popen(
        [streamlit_cmd, "run", str(ui_file), 
         "--server.port", "8507", 
         "--server.headless", "true",
         "--browser.gatherUsageStats", "false"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=str(project_root)
    )
    
    # Wait for server to be ready
    server_ready = False
    for i in range(30):  # 30 seconds timeout
        try:
            response = requests.get("http://localhost:8507", timeout=1)
            if response.status_code == 200:
                server_ready = True
                print(f"✅ Streamlit server ready after {i+1}s")
                break
        except requests.exceptions.ConnectionError:
            time.sleep(1)
        except Exception as e:
            print(f"   Waiting... ({i+1}s)")
            time.sleep(1)
    
    if not server_ready:
        proc.terminate()
        raise RuntimeError("Streamlit server failed to start within 30 seconds")
    
    yield "http://localhost:8507"
    
    # Cleanup
    print("\n🛑 Shutting down Streamlit server...")
    proc.send_signal(signal.SIGTERM)
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
    print("✅ Server stopped")


@pytest.fixture(scope="session")
def base_url(streamlit_server):
    """Provide base URL for tests"""
    return streamlit_server
