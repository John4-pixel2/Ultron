#!/bin/bash

# 🚀 Master Sommelier's Model Health Check Script
# This script automates the process of testing model availability.
# It starts the local FreeLLMAPI server in the background, runs the test,
# and then cleans up the server process.

# --- Configuration ---
PROJECT_ROOT=$(pwd)
SERVER_DIR="$PROJECT_ROOT/freellmapi/server"
TEST_SCRIPT="$PROJECT_ROOT/tests/test_model_availability.py"

# --- Functions ---
cleanup() {
    echo "\n🛑 Stopping the FreeLLMAPI server..."
    if [ -n "$SERVER_PID" ]; then
        kill $SERVER_PID > /dev/null 2>&1
        echo "✅ Server stopped."
    fi
    exit
}

# Trap script exit to clean up the background server process
trap cleanup EXIT

# --- Main Execution ---
echo "--- 🔬 Starting Model Health Check ---"

# 1. Check for the server directory and its package.json
if [ ! -f "$SERVER_DIR/package.json" ]; then
    echo "❌ Error: The 'package.json' was not found in $SERVER_DIR"
    echo "Please ensure the 'freellmapi/server' directory and its contents are correct."
    exit 1
fi

# 2. Start the Node.js server in the background
echo "▶️  Starting the FreeLLMAPI server in the background..."
cd "$SERVER_DIR"
npm start &
SERVER_PID=$!
cd "$PROJECT_ROOT"

# Give the server a moment to start up
sleep 5

echo "✅ Server started with PID: $SERVER_PID"

# 3. Check for and run the Python availability test
if [ ! -f "$TEST_SCRIPT" ]; then
    echo "❌ Error: The test script was not found at $TEST_SCRIPT"
    echo "Please ensure 'tests/test_model_availability.py' exists."
    exit 1
fi

echo "\n🔬 Running the model availability test script..."
python3 "$TEST_SCRIPT"

echo "\n--- ✅ Health Check Complete ---"