"""
Manual test script for the supervisor update system.
This script demonstrates how the update system works.
"""
import http.server
import os
import socketserver
import sys
import tempfile
import threading
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))
TEST_PORT = 8000
TEST_VERSION = '1.0.0'
TEST_UPDATE_VERSION = '1.1.0'

class MockUpdateRequestHandler(http.server.BaseHTTPRequestHandler):
    """Simple HTTP server to mock the update API."""

    def do_GET(self):
        if self.path == '/version':
            print(f'\n🔍 Received version check request')
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {'version': TEST_UPDATE_VERSION, 'changelog': 'Test update with new features and improvements', 'download_url': f'http://localhost:{TEST_PORT}/update.zip'}
            self.wfile.write(json.dumps(response).encode())
            print(f'📤 Sent update info: {response}')
        elif self.path == '/update.zip':
            print(f'\n⬇️  Received update download request')
            import io
            import zipfile
            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, 'w') as zipf:
                manifest = {'version': TEST_UPDATE_VERSION, 'files': ['src/updater.py'], 'post_update_script': 'post_update.py'}
                zipf.writestr('update_manifest.json', json.dumps(manifest))
                zipf.writestr('post_update.py', 'print("\n✅ Post-update script executed successfully")\n' + 'with open("update_success.txt", "w") as f:\n' + '    f.write("Update completed successfully")\n')
                zipf.writestr('src/updater.py', f'# Updated to version {TEST_UPDATE_VERSION}\n' + 'print("This is the updated version of the updater module")\n')
            self.send_response(200)
            self.send_header('Content-type', 'application/zip')
            self.send_header('Content-Length', str(buffer.tell()))
            self.end_headers()
            self.wfile.write(buffer.getvalue())
            print(f'📦 Sent update package (version {TEST_UPDATE_VERSION})')
        else:
            self.send_error(404, 'Not Found')

def run_mock_server():
    """Start the mock update server."""
    print(f'🚀 Starting mock update server on port {TEST_PORT}...')
    print(f'   Serving test version: {TEST_UPDATE_VERSION}')
    print('   Endpoints:')
    print(f'   - GET /version - Returns update information')
    print(f'   - GET /update.zip - Downloads the update package')
    print('\nPress Ctrl+C to stop the server\n')
    with socketserver.TCPServer(('', TEST_PORT), MockUpdateRequestHandler) as httpd:
        httpd.serve_forever()

def test_update_flow():
    """Test the update flow manually."""
    from src.updater import SupervisorUpdater
    print('\n' + '=' * 50)
    print('🧪 TESTING UPDATE FLOW')
    print('=' * 50)
    print(f'\n🔧 Initializing updater (current version: {TEST_VERSION})')
    updater = SupervisorUpdater(current_version=TEST_VERSION, update_url=f'http://localhost:{TEST_PORT}')
    print('\n🔄 Checking for updates...')
    update_info = updater.check_for_updates()
    if not update_info:
        print('❌ No updates available or error checking for updates')
        return False
    print(f'\n📥 Update available: {update_info['version']}')
    print(f'   Changelog: {update_info.get('changelog', 'No changelog')}')
    print('\n⬇️  Downloading update...')
    if not updater.download_update(update_info):
        print('❌ Failed to download update')
        return False
    print('\n🔄 Applying update...')
    if not updater.apply_update():
        print('❌ Failed to apply update')
        return False
    print('\n✅ Update applied successfully!')
    print('   The supervisor will now restart with the new version.')
    return True
if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Test the supervisor update system')
    parser.add_argument('--server', action='store_true', help='Run the mock update server')
    parser.add_argument('--test', action='store_true', help='Test the update flow')
    args = parser.parse_args()
    if args.server:
        run_mock_server()
    elif args.test:
        test_update_flow()
    else:
        print('Please specify --server or --test')
        print('\nExamples:')
        print('  python test_update_manual.py --server  # Run the mock update server')
        print('  python test_update_manual.py --test    # Test the update flow')
