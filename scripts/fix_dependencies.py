"""
Dependency Fixer for Supabase/Websockets.
"""

import subprocess
import sys


def fix_websockets():
    print("🔧 Fixing websockets dependency...")
    try:
        # Upgrade websockets to the latest version
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--upgrade", "websockets"]
        )
        print("✅ Websockets upgraded.")

        # Verify import
        import websockets

        print(f"✅ Websockets version: {websockets.__version__}")

        # Check for asyncio support (simple check)
        try:
            from websockets.asyncio.client import connect

            print("✅ websockets.asyncio is available!")
        except ImportError:
            print("⚠️ websockets.asyncio still missing. You might need version 13.0+.")

    except Exception as e:
        print(f"❌ Error updating websockets: {e}")


if __name__ == "__main__":
    fix_websockets()
