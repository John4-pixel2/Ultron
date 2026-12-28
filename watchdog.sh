#!/bin/zsh
# Keep the Ultron HUD alive. Run by launchd every 60 s (com.ultron.watchdog).
# Deliberate closes/shutdowns write .watchdog_graceful (main.py), so the
# watchdog stays idle instead of resurrecting a HUD the Boss closed.
DIR="$(cd "$(dirname "$0")" && pwd)" || exit 1
cd "$DIR" || exit 1

if [[ -f "$DIR/.watchdog_graceful" ]]; then
  exit 0
fi

PATTERN='Python( -u)? main\.py$'
if pgrep -f "$PATTERN" >/dev/null 2>&1; then
  exit 0
fi

echo "[$(date '+%Y-%m-%d %H:%M:%S')] HUD nicht aktiv — Neustart" >> /private/tmp/ultron_watchdog.log
./restart.sh >> /private/tmp/ultron_watchdog.log 2>&1
