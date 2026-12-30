"""
Compatibility shim for the ai_logging module.

This module catches imports from the old 'utils' path and redirects them
to the new 'app_utils' path, issuing a warning to prompt developers
to update their code.
"""

import warnings

warnings.warn(
    "The 'utils.ai_logging' module path is deprecated. Please update the import to use 'app_utils.ai_logging'.",
    DeprecationWarning,
    stacklevel=2,
)
from app_utils.ai_logging import *
