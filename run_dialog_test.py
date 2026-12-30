"""
Runnable test script for the Dialog System.

This script can be run directly from the project root.
"""

import asyncio
import logging
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".sandbox", "src"))
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)
from ai.dialog.test_dialog_system import main

if __name__ == "__main__":
    print("Starting Dialog System Test...")
    asyncio.run(main())
