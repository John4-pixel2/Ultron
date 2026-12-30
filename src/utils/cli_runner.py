"""
CLI Runner Utility.

Standardizes the execution of command-line scripts, handling logging,
argument parsing, and error reporting.
"""

import argparse
import logging
import sys
from pathlib import Path
from typing import Callable, Optional


class CLIRunner:
    def __init__(self, description: str):
        self.parser = argparse.ArgumentParser(description=description)
        self.parser.add_argument(
            "--project-root", default=".", help="Path to the project root"
        )
        self.parser.add_argument(
            "--verbose", "-v", action="store_true", help="Enable verbose logging"
        )

    def add_argument(self, *args, **kwargs):
        """Proxy to add arguments to the parser."""
        self.parser.add_argument(*args, **kwargs)

    def run(self, main_func: Callable[[argparse.Namespace, Path], None]):
        """
        Executes the main function with standard setup.

        Args:
            main_func: A function that takes (args, project_root)
        """
        args = self.parser.parse_args()

        # Setup logging
        level = logging.DEBUG if args.verbose else logging.INFO
        logging.basicConfig(
            level=level,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%H:%M:%S",
        )
        logger = logging.getLogger("CLIRunner")

        project_root = Path(args.project_root).resolve()

        try:
            logger.info(f"🚀 Starting: {self.parser.description}")
            main_func(args, project_root)
            logger.info("✅ Completed successfully.")
        except KeyboardInterrupt:
            logger.warning("\n🛑 Operation cancelled by user.")
            sys.exit(130)
        except Exception as e:
            logger.error(f"💥 Fatal Error: {e}")
            if args.verbose:
                import traceback

                traceback.print_exc()
            sys.exit(1)
