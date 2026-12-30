#!/bin/bash
# ci-local.sh — Lokale Replik des GitHub Actions "Tests"-Workflows.
#
# Zweck: CI-Failures LOKAL reproduzieren bevor gepusht wird.
# Regel: "lokal grün = CI grün". Siehe docs/CI_LEARNINGS.md.
#
# Usage:
#   ./scripts/ci-local.sh            # venv + deps + voller Test-Loop
#   ./scripts/ci-local.sh --quick    # nur geänderte Dateien seit letztem Lauf
#   ./scripts/ci-local.sh --file tests/test_banking.py
#
# HINWEIS: Die pip install-Liste unten spiegelt .github/workflows/tests.yml.
# Bei Änderungen dort muss diese Liste synchronisiert werden.

set -u

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

VENV_DIR="${CI_LOCAL_VENV:-$HOME/.cache/ci-venv312}"
PYTHON_BIN="${PYTHON_BIN:-python3.12}"
TIMEOUT="${CI_TIMEOUT:-180}"

# Exakt die Deps aus .github/workflows/tests.yml (Stand: caf05cb)
DEPS="pytest pytest-cov pytest-asyncio streamlit fastapi uvicorn pydantic python-dotenv python-multipart supabase psycopg2-binary sqlalchemy requests aiofiles pyyaml python-json-logger aiosqlite aiohttp pylint backoff groq playwright dashscope pytest-mock"

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'

log()  { echo -e "${GREEN}[ci-local]${NC} $1"; }
warn() { echo -e "${YELLOW}[ci-local]${NC} $1"; }
err()  { echo -e "${RED}[ci-local]${NC} $1"; }

# --- Argumente ---
QUICK=0
SINGLE_FILE=""
for arg in "$@"; do
  case "$arg" in
    --quick) QUICK=1 ;;
    --file) shift_next=1 ;;
    tests/*.py) SINGLE_FILE="$arg" ;;
  esac
done
# --file Wert separat parsen (einfacher:) 
if [ "${1:-}" = "--file" ]; then SINGLE_FILE="${2:-}"; fi

# --- 1. Venv ---
if [ ! -x "$VENV_DIR/bin/python" ]; then
  log "Erstelle venv: $VENV_DIR (Python $PYTHON_BIN)"
  "$PYTHON_BIN" -m venv "$VENV_DIR" || { err "venv creation failed"; exit 1; }
fi
PY="$VENV_DIR/bin/python"
PIP="$VENV_DIR/bin/pip"

# --- 2. Deps (idempotent) ---
log "Installiere/prüfe Dependencies..."
$PIP install -q --upgrade pip 2>/dev/null
$PIP install -q $DEPS || { err "pip install failed"; exit 1; }

# --- 3. Test-Loop (exakt wie tests.yml) ---
FAILED=0
PASS=0
SKIP=0
TIMEOUTS=0

# Portabler Timeout: GNU timeout (Linux) > gtimeout (macOS coreutils) > bash builtin
if command -v timeout >/dev/null 2>&1; then
  TIMEOUT_CMD="timeout"
elif command -v gtimeout >/dev/null 2>&1; then
  TIMEOUT_CMD="gtimeout"
else
  TIMEOUT_CMD=""
  warn "Kein GNU timeout — nutze bash-builtin (langsamer, aber portabel)"
fi

# Führt "$@" mit Timeout aus. Returncode 124 bei Timeout (wie GNU timeout).
run_with_timeout() {
  local secs="$1"; shift
  if [ -n "$TIMEOUT_CMD" ]; then
    $TIMEOUT_CMD "$secs" "$@"
    return $?
  fi
  "$@" &
  local pid=$!
  local waited=0
  while kill -0 "$pid" 2>/dev/null; do
    if [ $waited -ge "$secs" ]; then
      kill -9 "$pid" 2>/dev/null
      wait "$pid" 2>/dev/null
      return 124
    fi
    sleep 1
    waited=$((waited+1))
  done
  wait "$pid"
  return $?
}

run_file() {
  local f="$1"
  echo ""
  echo "=== $f ==="
  case "$f" in
    tests/test_workflow_engine.py|tests/test_supervisor_validation.py) T=600 ;;
    *) T="$TIMEOUT" ;;
  esac
  run_with_timeout "$T" "$PY" -m pytest "$f" -q --tb=short --cov=src --cov-append
  local rc=$?
  if [ $rc -eq 0 ]; then
    PASS=$((PASS+1))
  elif [ $rc -eq 5 ]; then
    SKIP=$((SKIP+1))   # keine Tests in Datei (Helper-Modul)
  elif [ $rc -eq 124 ]; then
    TIMEOUTS=$((TIMEOUTS+1)); FAILED=$((FAILED+1))
    err "TIMEOUT nach ${TIMEOUT}s: $f"
  else
    FAILED=$((FAILED+1))
    err "FAILED (rc=$rc): $f"
  fi
}

if [ -n "$SINGLE_FILE" ]; then
  run_file "$SINGLE_FILE"
else
  for f in tests/test_*.py; do
    [ -f "$f" ] || continue
    run_file "$f"
  done
fi

# --- 4. Summary ---
echo ""
echo "=================================================="
log "ERGEBNIS: $PASS passed, $FAILED failed, $SKIP no-tests, $TIMEOUTS timeouts"
if [ $FAILED -eq 0 ]; then
  log "✅ LOKAL GRÜN — safe to push"
  exit 0
else
  err "❌ LOKAL ROT — erst fixen, dann pushen"
  exit 1
fi
