#!/bin/zsh
# Ultron HUD schnell neu starten (lädt geänderte Tools/Prompt/Briefing neu).
# Usage: ./restart.sh
cd "$(dirname "$0")" || exit 1

pids=($(pgrep -f "Python main.py"))
if (( ${#pids[@]} > 0 )); then
  kill ${pids[@]} 2>/dev/null
  sleep 1
  still=($(pgrep -f "Python main.py"))
  if (( ${#still[@]} > 0 )); then
    kill -9 ${still[@]} 2>/dev/null
  fi
fi

nohup .venv/bin/python main.py >> /private/tmp/ultron.log 2>&1 &
echo "Ultron neu gestartet (PID $!) — Log: /tmp/ultron.log"
