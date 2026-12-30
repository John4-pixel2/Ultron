#!/bin/bash
#
# Wrapper script for share_with_ai.py
#
# This script handles the complexities of Python's import path, allowing the tool
# to be run easily from anywhere without ModuleNotFoundErrors. It ensures that
# the project's 'src' directory is always discoverable.
#

# Get the absolute path of the directory containing this script
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"

# Navigate up one level to the project's root directory
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Set the PYTHONPATH to the project root, so Python can find the 'src' package
export PYTHONPATH="$PROJECT_ROOT"

# Execute the Python script, passing along any command-line arguments
python3 "$PROJECT_ROOT/tools/share_with_ai.py" "$@"
