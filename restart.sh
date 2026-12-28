#!/bin/zsh
# Ultron HUD schnell neu starten (lädt geänderte Tools/Prompt/Briefing neu).
# Usage: ./restart.sh
cd "$(dirname "$0")" || exit 1

# Anchor to the end of the real interpreter command line; an unanchored
# pattern would also match the shell that invoked this script.
PATTERN='Python( -u)? main\.py$'
pids=($(pgrep -f "$PATTERN"))
if (( ${#pids[@]} > 0 )); then
  kill ${pids[@]} 2>/dev/null
  sleep 1
  still=($(pgrep -f "$PATTERN"))
  if (( ${#still[@]} > 0 )); then
    kill -9 ${still[@]} 2>/dev/null
  fi
fi

# Start in a new session so the HUD survives the invoking shell/process group
# being cleaned up (nohup alone keeps the same process group).
pid=$(.venv/bin/python - "$PWD" <<'PY'
import subprocess, sys
log = open("/private/tmp/ultron.log", "ab")
p = subprocess.Popen(
    [".venv/bin/python", "-u", "main.py"],
    cwd=sys.argv[1],
    stdin=subprocess.DEVNULL,
    stdout=log,
    stderr=subprocess.STDOUT,
    start_new_session=True,
)
print(p.pid)
PY
)
echo "Ultron neu gestartet (PID $pid) — Log: /tmp/ultron.log"
