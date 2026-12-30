import sys
from pathlib import Path

# Add project root and .sandbox to path
PROJECT_ROOT = Path(__file__).parent.parent
SANDBOX_ROOT = PROJECT_ROOT / ".sandbox"
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(SANDBOX_ROOT))

print("--- Debugging Python Path ---")
print(f"Project Root: {PROJECT_ROOT}")
print(f"Sandbox Root: {SANDBOX_ROOT}")
print("\nsys.path:")
for p in sys.path:
    print(f"  - {p}")

print("\n--- Attempting Import ---")
try:
    import src

    print(f"✅ Successfully imported src from: {src.__file__}")
except ImportError as e:
    print(f"❌ Failed to import src: {e}")

try:
    from src.utils.cli_runner import CLIRunner

    print("✅ Successfully imported CLIRunner")
except ImportError as e:
    print(f"❌ Failed to import CLIRunner: {e}")
