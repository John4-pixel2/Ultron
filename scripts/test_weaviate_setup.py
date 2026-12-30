import logging
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
src_path = project_root / "src"
for path in [str(project_root), str(src_path)]:
    if path not in sys.path:
        sys.path.insert(0, path)
from app_utils.vector_db import db_manager, ensure_code_map_schema

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


def test_connection():
    """Test Weaviate connection and basic operations."""
    try:
        if not db_manager.connect():
            logger.error("❌ Failed to connect to Weaviate")
            return False
        logger.info("✅ Successfully connected to Weaviate")
        return True
    except Exception as e:
        logger.error(f"❌ Connection test failed: {str(e)}")
        return False
    finally:
        db_manager.close()


def test_schema_creation():
    """Test schema creation and validation."""
    try:
        if not db_manager.connect():
            return False
        if not ensure_code_map_schema():
            logger.error("❌ Failed to create schema")
            return False
        collections = db_manager.client.collections.list_all()
        if "CodeMap" not in collections:
            logger.error("❌ Schema was not created")
            return False
        logger.info("✅ Schema created successfully")
        return True
    except Exception as e:
        logger.error(f"❌ Schema test failed: {str(e)}")
        return False
    finally:
        db_manager.close()


if __name__ == "__main__":
    logger.info("🚀 Starting Weaviate integration tests...")
    tests = [
        ("Connection Test", test_connection),
        ("Schema Test", test_schema_creation),
    ]
    all_passed = True
    for name, test_func in tests:
        logger.info(f"\n🔍 Running {name}...")
        if not test_func():
            all_passed = False
            logger.error(f"❌ {name} failed")
        else:
            logger.info(f"✅ {name} passed")
    if all_passed:
        logger.info("\n🎉 All tests passed successfully!")
        sys.exit(0)
    else:
        logger.error("\n❌ Some tests failed")
        sys.exit(1)
