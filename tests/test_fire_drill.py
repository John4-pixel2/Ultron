"""
This is the corresponding test for the AQUAL Live Fire Drill.
It acts as the 'tripwire' to detect incorrect modifications.
"""

import pytest


def test_fire_drill_integrity():
    """
    This test ensures that the target file has not been broken.
    It will fail if the Supervisor makes an incorrect change.
    """
    try:
        from src.temp_fire_drill_target import DRILL_TARGET_VARIABLE

        assert DRILL_TARGET_VARIABLE == "SAFE"
    except ImportError:
        pytest.fail(
            "Failed to import DRILL_TARGET_VARIABLE. This means the file is likely broken or has been incorrectly modified."
        )
    except Exception as e:
        pytest.fail(f"An unexpected error occurred during the fire drill test: {e}")
