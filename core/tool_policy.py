"""Central policy and confirmation gate for every Ultron tool call.

A tool is classified as:

  allow   — trusted, read-only or low-risk; runs immediately
  confirm — sensitive/irreversible; parked in core.confirm until a human
            presses CONFIRM on the HUD
  deny    — clearly catastrophic; never reaches the handler

Unknown tools and plugins default to ``confirm`` (fail closed).  Two actions
(``computer_settings`` and ``sommelier_approval``) already call
``core.confirm.request`` themselves for their irreversible branches; they are
marked self-gated here so the user is asked once, not twice.

Every decision is written to the tamper-evident ToolAuditLog with
kind="policy", so the hash chain shows not only what ran but also what was
allowed, denied or waiting for confirmation.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Callable

from core import confirm
from core.tool_audit import sanitize_params

ALLOW = "allow"
CONFIRM = "confirm"
DENY = "deny"

_KIND = "policy"


@dataclass(frozen=True)
class PolicyDecision:
    action: str
    reason: str
    title: str = ""
    detail: str = ""


def _brief(parameters: Any, limit: int = 240) -> str:
    clean = sanitize_params(parameters if isinstance(parameters, dict) else {"value": parameters})
    text = json.dumps(clean, ensure_ascii=False, sort_keys=True, default=str)
    if len(text) > limit:
        return text[:limit] + f"…({len(text)} chars)"
    return text


# Tools whose handlers already put their own irreversible branches behind
# core.confirm.request. Keeping them allowed here avoids a double banner.
_SELF_GATED_TOOLS = frozenset({"computer_settings", "sommelier_approval"})

# Trusted, low-risk or read-only tools.
_SAFE_TOOLS = frozenset({
    # inline tools from main.py
    "save_memory", "recall_memory", "undo", "system_status",
    "close_camera", "screen_process", "manage_monitor",
    # bundled actions
    "airspace_sentinel", "audio_matrix", "bounty_hunter", "browser_control",
    "cerebro_memory", "chronos_predictive", "clipboard_control",
    "cloud_watchtower", "computer_control", "drone_swarm", "flight_finder",
    "gesture_control", "ghost_pilot", "media_controller", "network_auditor",
    "network_scanner", "open_app", "optical_hud", "quick_timer", "reminder",
    "screen_mind_read", "sommelier_ask", "sommelier_backend_status",
    "decision_council",
    "video_player", "voice_matrix", "war_room", "weather_report",
    "web_autopilot", "web_search", "workspace_matrix", "workspace_recall",
    "youtube_video",
})

# For these tools only the listed action values are read-only. Any other
# action on the tool requires confirmation.
_READONLY_ACTIONS: dict[str, frozenset[str]] = {
    "file_controller": frozenset({"list", "read", "find", "largest", "disk_usage", "info"}),
    "purge_protocol": frozenset({"scan", "audit", "check", "inspect", "preview"}),
    "code_helper": frozenset({"explain", "screen_debug"}),
    "file_processor": frozenset({
        "describe", "ocr", "analyze", "style", "colors", "read", "extract_text", "info",
        "summarize", "translate_hint", "word_count", "to_bullet", "stats",
        "validate", "review", "explain", "transcribe", "list",
    }),
    "git_sentinel": frozenset({"status", "diff", "changes", "summary", "log", "history", "timeline"}),
    "process_manager": frozenset({"list", "top", "show", "find", "search", "check", "focus", "foreground", "switch_to"}),
    "macro_protocol": frozenset({"list", "show", "all"}),
    "system_utility": frozenset({"network_info", "battery", "open_folder"}),
    "omni_telepathy": frozenset({"status"}),
    "biometric_sentinel": frozenset({"authenticate", "status"}),
    "android_bridge": frozenset({"devices", "info", "mirror", "screenshot"}),
    "sentry_protocol": frozenset({"status", "check", "info", "gallery", "snapshots", "logs", "breaches", "deactivate", "disarm", "stop", "disable"}),
    "desktop_control": frozenset({"wallpaper", "wallpaper_url", "current_wallpaper", "list", "stats"}),
    "meeting_scribe": frozenset({"status", "list", "stop"}),
    "iot_overlord": frozenset({"discover", "scan", "status"}),
    # search/list/locate are read-only; open only launches a cataloged http(s) URL natively.
    "project_library": frozenset({"search", "list", "locate", "open"}),
    "repo_bootstrap": frozenset({"detect"}),
}

# Tools that always need a human confirmation regardless of parameters.
_ALWAYS_CONFIRM = frozenset({
    "system_command", "self_evolution", "dev_agent", "send_message",
    "game_updater", "sommelier_swarm", "shutdown_jarvis", "repo_bootstrap",
})

_CONFIRM_META: dict[str, tuple[str, str]] = {
    "system_command": ("Run shell command?", "Executes a command on this computer."),
    "self_evolution": ("Install generated code?", "Writes a new action/plugin and hot-loads it into Ultron."),
    "dev_agent": ("Build project and run commands?", "Writes files, installs dependencies and runs a project."),
    "repo_bootstrap": ("Set up repository?", "Clones or opens a repo and runs only the steps listed below."),
    "agency_delegate": ("Run delegated developer task?", "An agency worker may write files and run verification commands inside the target repository."),
    "send_message": ("Send external message?", "Sends a message through the selected platform."),
    "game_updater": ("Update or install game?", "Downloads/installs game files and may run system changes."),
    "sommelier_swarm": ("Send command to Sommelier swarm?", "The Master Sommelier backend may execute a swarm/agent command."),
    "shutdown_jarvis": ("Shut down Ultron?", "Ends the HUD process."),
}

# Clearly catastrophic shell patterns are denied before confirmation. The list
# is intentionally narrow: ordinary destructive commands still reach the HUD
# confirmation banner instead of being silently refused.
_SHELL_DENY_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"(?i)\brm\s+(?:-[a-zA-Z]*[rf][a-zA-Z]*\s+)+(?:--no-preserve-root\s+)?/(?:\*|\s|$|[;&|])"),
     "recursive delete of root"),
    (re.compile(r"(?i)\brm\s+(?:-[a-zA-Z]*[rf][a-zA-Z]*\s+)+(?:~|\$HOME)(?:\s|/|\*|$|[;&|])"),
     "recursive delete of home directory"),
    (re.compile(r":\s*\(\s*\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:"),
     "fork bomb"),
    (re.compile(r"(?i)\bmkfs(?:\.[a-z0-9]+)?\b"),
     "filesystem format"),
    (re.compile(r"(?i)\bdd\b[^\n]*\bof=/dev/(?:sd|disk|nvme|mmcblk|rdisk)"),
     "raw disk overwrite"),
    (re.compile(r"(?i)>\s*/dev/(?:sd|disk|nvme|mmcblk|rdisk)"),
     "raw disk overwrite"),
    (re.compile(r"(?i)\b(?:format\s+[a-z]:|del\s+/f\s+/s\s+/q\s+c:\\(?:windows|winnt)|rd\s+/s\s+/q\s+c:\\(?:windows|winnt))"),
     "destructive Windows command"),
]


def _confirm_meta(name: str, action: str = "") -> tuple[str, str]:
    if name in _CONFIRM_META:
        return _CONFIRM_META[name]
    suffix = f" ({action})" if action else ""
    return (f"Run tool '{name}'{suffix}?", "This tool is not in the trusted policy list, so it needs confirmation.")


def _action_value(parameters: dict) -> str:
    return str(parameters.get("action") or "").strip().lower()


def evaluate_policy(name: str, parameters: Any = None) -> PolicyDecision:
    """Pure classification of one tool call; never executes anything."""
    tool = str(name or "").strip()
    params = parameters if isinstance(parameters, dict) else {}

    if tool in _SELF_GATED_TOOLS:
        return PolicyDecision(ALLOW, "self-gated by action via core.confirm")
    if tool in _SAFE_TOOLS:
        return PolicyDecision(ALLOW, "trusted low-risk/read-only tool")

    if tool == "agency_delegate":
        mode = str(params.get("mode") or params.get("action") or "analyze").strip().lower()
        if mode in ("analyze", "plan", "review", "inspect", "list", "roles"):
            return PolicyDecision(ALLOW, f"read-only agency_delegate mode '{mode}'")
        title, detail = _CONFIRM_META["agency_delegate"]
        repo = str(params.get("repo_path") or params.get("path") or "(missing)").strip()[:180]
        task = str(params.get("task") or params.get("description") or "").strip()[:200]
        verify = str(
            params.get("verify_command") or params.get("test_command") or "(none)"
        ).strip()[:200]
        return PolicyDecision(
            CONFIRM,
            f"agency_delegate mode '{mode or 'execute'}' requires confirmation",
            title,
            f"{detail}\nRepo: {repo}\nTask: {task}\nVerify: {verify}",
        )

    if tool == "system_command":
        command = str(params.get("command") or "")
        for pattern, label in _SHELL_DENY_PATTERNS:
            if pattern.search(command):
                return PolicyDecision(DENY, f"denied destructive shell pattern: {label}")
        title, detail = _CONFIRM_META["system_command"]
        return PolicyDecision(CONFIRM, "shell command requires confirmation", title,
                              f"{detail}\n{_brief(params)}")

    if tool == "repo_bootstrap":
        action = _action_value(params) or "bootstrap"
        title, detail = _CONFIRM_META["repo_bootstrap"]
        target = str(params.get("url") or params.get("path") or "(missing)").strip()
        if action == "detect":
            return PolicyDecision(ALLOW, "read-only action 'detect'")
        install = params.get("install", True)
        run_tests = params.get("run_tests", True)
        detail = (
            f"Action: {action}\nTarget: {target}\n"
            f"Install dependencies: {install} | Run tests: {run_tests}\n"
            "Clones/opens the repository and changes files on disk."
        )
        return PolicyDecision(CONFIRM, "repository bootstrap requires confirmation", title, detail)

    if tool in _READONLY_ACTIONS:
        action = _action_value(params)
        if action in _READONLY_ACTIONS[tool]:
            return PolicyDecision(ALLOW, f"read-only action '{action}'")
        title, detail = _confirm_meta(tool, action)
        return PolicyDecision(CONFIRM, f"action '{action or '(default)'}' requires confirmation",
                              title, f"{detail}\n{_brief(params)}")

    if tool in _ALWAYS_CONFIRM:
        title, detail = _CONFIRM_META[tool]
        return PolicyDecision(CONFIRM, "tool requires confirmation", title,
                              f"{detail}\n{_brief(params)}")

    title, detail = _confirm_meta(tool)
    return PolicyDecision(CONFIRM, "unrecognized tool requires confirmation (fail-closed)",
                          title, f"{detail}\n{_brief(params)}")


class ToolPolicyGate:
    """Checks every tool call and routes sensitive ones through core.confirm."""

    def __init__(self, audit=None):
        self._audit = audit

    def evaluate(self, name: str, parameters: Any = None) -> PolicyDecision:
        return evaluate_policy(name, parameters)

    def _record(self, name: str, parameters: Any, status: str, reason: str,
                source: str) -> None:
        if self._audit is None:
            return
        try:
            payload = {
                "source": source,
                "arguments": parameters if isinstance(parameters, dict) else {"value": parameters},
            }
            self._audit.record(name, payload, kind=_KIND, status=status, result=reason)
        except Exception as exc:
            print(f"[Policy] Audit write failed for '{name}': {exc}")

    def _request_confirmation(self, name: str, parameters: Any, decision: PolicyDecision,
                              run: Callable[[], Any], source: str) -> str:
        if confirm.pending_title():
            message = ("There is already a confirmation waiting on screen. "
                       "Ask the user to answer that one first.")
            self._record(name, parameters, "confirm_busy", "another confirmation is pending", source)
            return message

        def _confirmed():
            try:
                result = run()
            except Exception as exc:
                self._record(name, parameters, "confirmed_error",
                             f"{type(exc).__name__}: {exc}", source)
                raise
            self._record(name, parameters, "confirmed_ok",
                         "executed after human confirmation", source)
            return result

        message = confirm.request(
            key=f"tool:{name}",
            title=decision.title or name,
            detail=decision.detail,
            run=_confirmed,
        )
        if message.startswith("[CONFIRMATION_PENDING]"):
            self._record(name, parameters, "confirm_requested", decision.reason, source)
        else:
            self._record(name, parameters, "confirm_unavailable", message[:160], source)
        return message

    def dispatch(self, name: str, parameters: Any, run: Callable[[], Any],
                 *, source: str = "hud") -> Any:
        """Execute ``run`` only if policy allows it or a human confirms it."""
        decision = self.evaluate(name, parameters)
        if decision.action == DENY:
            message = f"Blocked by policy: {decision.reason}."
            self._record(name, parameters, "deny", decision.reason, source)
            return message
        if decision.action == ALLOW:
            self._record(name, parameters, "allow", decision.reason, source)
            return run()
        return self._request_confirmation(name, parameters, decision, run, source)

    def precheck(self, name: str, parameters: Any, *, source: str = "live",
                 confirmed_run: Callable[[], Any] | None = None) -> tuple[bool, str]:
        """Non-blocking check for the async Live path.

        Returns (True, "") when the caller may run its own path. Returns
        (False, message) when denied or parked behind confirmation.
        """
        decision = self.evaluate(name, parameters)
        if decision.action == ALLOW:
            self._record(name, parameters, "allow", decision.reason, source)
            return True, ""
        if decision.action == DENY:
            self._record(name, parameters, "deny", decision.reason, source)
            return False, f"Blocked by policy: {decision.reason}."
        if confirmed_run is None:
            confirmed_run = lambda: "No executor available for confirmed tool."
        message = self._request_confirmation(name, parameters, decision, confirmed_run, source)
        return False, message
