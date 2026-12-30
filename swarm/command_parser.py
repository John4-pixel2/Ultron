#!/usr/bin/env python3
"""
🧠 Natural Language Swarm Command Parser
Converts natural language commands into structured swarm operations
"""

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum


class CommandType(Enum):
    """Types of swarm commands"""
    STATUS = "status"
    START = "start"
    STOP = "stop"
    ANALYZE = "analyze"
    IMPROVE = "improve"
    LEARN = "learn"
    FIX = "fix"
    DEPLOY = "deploy"
    MONITOR = "monitor"
    AGENT_SWITCH = "agent_switch"
    CUSTOM = "custom"
    COLLABORATE = "collaborate"
    PREDICT = "predict"
    OPTIMIZE = "optimize"
    VALIDATE = "validate"
    DEBUG = "debug"
    DOCUMENT = "document"


@dataclass
class ParsedCommand:
    """Parsed natural language command"""
    command_type: CommandType
    target: Optional[str] = None
    parameters: Dict[str, Any] = field(default_factory=dict)
    agent_name: Optional[str] = None
    agents: List[str] = field(default_factory=list)
    inner_command: Optional[CommandType] = None
    confidence: float = 0.0
    raw_text: str = ""
    normalized_text: str = ""


# Polite / conversational wrappers that hide the real intent
_POLITE_PREFIX = re.compile(
    r"^(?:please\s+|can you(?:\s+please)?\s+|could you(?:\s+please)?\s+|"
    r"would you(?:\s+please)?\s+|bitte\s+|kannst du(?:\s+bitte)?\s+|"
    r"könntest du(?:\s+bitte)?\s+|würdest du(?:\s+bitte)?\s+|"
    r"(?:urgent(?:ly)?|asap|immediately|dringend|sofort)\s+)+",
    re.IGNORECASE,
)

# /swarm, swarm:, swarm — not /ask (agent switch)
_SWARM_PREFIX = re.compile(
    r"^(?:/+)?(?:swarm|schwarm)\s*[:\-]?\s+",
    re.IGNORECASE,
)

_FILLER_WORDS = re.compile(
    r"\b(the|a|an|some|this|that|these|those|please|bitte|mal|doch)\b\s*",
    re.IGNORECASE,
)

_AGENT_SPLIT = re.compile(r"\s*(?:,|&|and|und|/|\+)\s*", re.IGNORECASE)

# Inner action after "ask X to <action> ..."
_INNER_ACTIONS: List[Tuple[re.Pattern, CommandType]] = [
    (re.compile(r"\b(debug|troubleshoot|diagnose|debugge)\b", re.I), CommandType.DEBUG),
    (re.compile(r"\b(fix|repair|resolve|solve|patch|reparier|beheb|lös)\w*\b", re.I), CommandType.FIX),
    (re.compile(r"\b(analy[sz]e|investigate|examine|review|untersuch|prüf)\w*\b", re.I), CommandType.ANALYZE),
    (re.compile(r"\b(optimiz|tune|speed up|faster|optimier)\w*\b", re.I), CommandType.OPTIMIZE),
    (re.compile(r"\b(improv|enhance|upgrade|refactor|besser|verbesser)\w*\b", re.I), CommandType.IMPROVE),
    (re.compile(r"\b(learn|study|research|lern|recherchier)\w*\b", re.I), CommandType.LEARN),
    (re.compile(r"\b(deploy|release|ship|publish|veröffentlich)\w*\b", re.I), CommandType.DEPLOY),
    (re.compile(r"\b(monitor|watch|track|überwach)\w*\b", re.I), CommandType.MONITOR),
    (re.compile(r"\b(validat|verif|quality check)\w*\b", re.I), CommandType.VALIDATE),
    (re.compile(r"\b(document|write docs|dokumentier)\w*\b", re.I), CommandType.DOCUMENT),
    (re.compile(r"\b(predict|forecast|vorhersag)\w*\b", re.I), CommandType.PREDICT),
    (re.compile(r"\b(collaborat|work together|zusammenarbeit)\w*\b", re.I), CommandType.COLLABORATE),
    (re.compile(r"\b(help|assist|support|hilf)\w*\b", re.I), CommandType.COLLABORATE),
]


class SwarmCommandParser:
    """
    Converts user natural language into structured swarm operations.

    Handles agent switching, multi-agent coordination, German/English phrasing,
    and /swarm slash-command prefixes.
    """

    def __init__(self):
        # AGENT_SWITCH first — safety-critical, must not be stolen by generic verbs
        self.patterns = {
            CommandType.AGENT_SWITCH: [
                r"^/ask\s+([A-Za-z][A-Za-z0-9_-]{2,20})\s+",
                r"^ask\s+([A-Za-z][A-Za-z0-9_-]{2,20})\s+to\s+",
                r"^tell\s+([A-Za-z][A-Za-z0-9_-]{2,20})\s+to\s+",
                r"^get\s+([A-Za-z][A-Za-z0-9_-]{2,20})\s+to\s+",
                r"^have\s+([A-Za-z][A-Za-z0-9_-]{2,20})\s+(?:to\s+)?",
                r"^switch\s+to\s+([A-Za-z][A-Za-z0-9_-]{2,20})",
                r"^change\s+to\s+([A-Za-z][A-Za-z0-9_-]{2,20})",
                r"^talk\s+to\s+([A-Za-z][A-Za-z0-9_-]{2,20})",
                r"^assign\s+(?:this\s+)?(?:to\s+)?([A-Za-z][A-Za-z0-9_-]{2,20})",
                r"^hand\s+(?:this\s+)?off\s+to\s+([A-Za-z][A-Za-z0-9_-]{2,20})",
                r"^route\s+(?:this\s+)?(?:to\s+)?([A-Za-z][A-Za-z0-9_-]{2,20})",
                r"^frage\s+([A-Za-z][A-Za-z0-9_-]{2,20})\s+",
                r"^sag\s+([A-Za-z][A-Za-z0-9_-]{2,20})\s+(?:er|sie|dass|soll|to)\s+",
                r"^übergib\s+(?:das\s+)?(?:an\s+)?([A-Za-z][A-Za-z0-9_-]{2,20})",
            ],
            CommandType.COLLABORATE: [
                r"^(?:collaborate|work\s+together|team\s+up|pair\s+(?:up|program)|co[- ]?develop)",
                r"^(?:join\s+forces|combine\s+efforts|together\s+(?:please\s+)?(?:fix|work|analyze|improve))",
                r"^(?:let|have|ask|tell)\s+.+\s+(?:work\s+together|collaborate|team\s+up|pair)",
                r"^(?:zusammenarbeit|kollaborier|gemeinsam\s+(?:arbeiten|fixen|analysieren))",
                r"^lass\s+.+\s+zusammenarbeit",
            ],
            CommandType.LEARN: [
                r"^(?:learn|study|research|explore|figure\s+out|understand|get\s+smart\s+on)",
                r"^(?:deep\s+dive|master|become\s+expert)",
                r"^(?:run|start|begin)\s+(?:a\s+)?(?:learning|research)\s+cycle",
                r"^(?:lern|studier|recherchier|erforschen|herausfinden)",
            ],
            CommandType.STATUS: [
                r"^(?:show\s+)?status$",
                r"^(?:get\s+)?(?:current\s+)?state$",
                r"^(?:how\s+are\s+)?things(?:\s+going)?\??$",
                r"^what'?s\s+happening",
                r"^(?:report|summary|overview|progress)\b",
                r"^what'?s\s+(?:the\s+)?status",
                r"^(?:give\s+me\s+)?(?:an\s+)?(?:update|report)\b",
                r"^(?:how(?:'s| is) it going)\??$",
                r"^(?:stand|übersicht|fortschritt)\b",
                r"^wie\s+(?:läuft'?s|steht'?s|sieht'?s\s+aus)",
            ],
            CommandType.STOP: [
                r"^(?:stop|halt|pause|terminate|cancel|abort)\b",
                r"^(?:shut\s+down|cease|disable)\b",
                r"^(?:enough|stop\s+it)\b",
                r"^(?:stopp\w*|anhalten|beenden|abbrechen)\b",
            ],
            CommandType.DEBUG: [
                r"^(?:debug|troubleshoot|diagnose)\b",
                r"^(?:find\s+the\s+bug|locate\s+(?:the\s+)?issue|step\s+through|trace\s+execution)",
                r"^(?:debugge|fehler\s+(?:finden|suchen))\b",
            ],
            CommandType.PREDICT: [
                r"^(?:predict|forecast|anticipate|expect)\b",
                r"^(?:prepare\s+for|plan\s+ahead|proactive\s+analysis|preventive\s+action)",
                r"^(?:vorhersag|prognostizier)\w*\b",
            ],
            CommandType.DOCUMENT: [
                r"^(?:document|write\s+docs|create\s+documentation|generate\s+docs)\b",
                r"^(?:update\s+wiki|record\s+findings)\b",
                r"^(?:dokumentier|doku\s+(?:schreiben|erstellen))\w*\b",
            ],
            CommandType.VALIDATE: [
                r"^(?:validate|verify|confirm)\b",
                r"^(?:test\s+thoroughly|quality\s+check|ensure\s+quality|guarantee\s+correctness)",
                r"^(?:validier|verifizier)\w*\b",
            ],
            CommandType.OPTIMIZE: [
                r"^(?:optimize|tune|fine[- ]tune)\b",
                r"^(?:make\s+(?:it\s+|the\s+\w+\s+)?faster|speed\s+up|boost\s+performance)",
                r"^make\s+.+\s+faster\b",
                r"^(?:reduce\s+overhead|minimize\s+cost)",
                r"^(?:optimier)\w*\b",
            ],
            CommandType.ANALYZE: [
                r"^(?:analy[sz]e|investigate|examine)\b",
                r"^(?:look\s+(?:at|into)|review)\b",
                r"^what'?s\s+(?:wrong\s+with|the\s+problem\s+with)",
                r"^(?:check)\s+(?:the\s+)?(?:logs?|errors?|code|system|auth)",
                r"^(?:analysier|untersuch|prüfe)\w*\b",
                r"^analysier\w*\s+(?:die\s+|den\s+|das\s+)?",
            ],
            CommandType.IMPROVE: [
                r"^(?:improve|enhance|upgrade)\b",
                r"^(?:make\s+(?:it\s+)?better|fix\s+up|refactor|level\s+up|supercharge)\b",
                r"^(?:verbesser|aufwerten)\w*\b",
            ],
            CommandType.FIX: [
                r"^(?:fix|repair|resolve|solve|patch)\b",
                r"^(?:deal\s+with|handle|tackle)\b",
                r"^(?:reparier|beheb|lös)\w*\b",
            ],
            CommandType.DEPLOY: [
                r"^(?:deploy|release|ship|push)\b",
                r"^(?:go\s+live|roll\s+out|make\s+live|publish|go\s+to\s+production)\b",
                r"^(?:veröffentlich|ausrollen)\w*\b",
            ],
            CommandType.MONITOR: [
                r"^(?:monitor|watch|observe|track)\b",
                r"^(?:keep\s+an\s+eye\s+on|supervise|watch\s+over|guard)\b",
                r"^(?:überwach|beobachte)\w*\b",
            ],
            CommandType.START: [
                r"^(?:start|begin|launch|initiate|activate|enable)\b",
                r"^(?:run|execute|kick\s+off)\b",
                r"^(?:power\s+on|boot\s+up)\b",
                r"^(?:let'?s\s+(?:start|begin|go)|go\s+ahead\s+and\s+(?:start|begin))\b",
                r"^(?:start|beginn)\w*\b",
            ],
        }

        self.known_agents = {
            "john", "mary", "alex", "sarah", "mike", "lisa", "david", "emma",
            "analyst", "proposer", "executor", "validator", "librarian", "observer",
            "sommelier", "master", "coordinator", "developer", "designer", "tester",
            "cognitive", "security", "ui", "ux", "architect", "backend", "frontend",
            "performance", "optimization", "automation", "integration", "validation",
            "documentation", "monitoring", "debugging", "collaboration", "prediction",
        }

        self._command_verbs = {
            "improve", "improving", "optimize", "start", "starting", "begin", "stop",
            "analyze", "analyse", "analysiere", "fix", "debug", "learn", "deploy",
            "monitor", "validate", "document", "predict", "review", "check", "run",
            "make", "get", "ask", "tell",
        }

        self.target_patterns = [
            r"(?:improve|optimize|enhance|upgrade|fix|repair|resolve|solve|debug)\s+(?:the\s+)?([a-zA-Z0-9][a-zA-Z0-9\s_-]{1,40}?)(?:\s+(?:performance|issue|bug|error|problem))?$",
            r"(?:start|begin|launch|initiate)\s+(?:the\s+)?([a-zA-Z0-9][a-zA-Z0-9\s_-]{1,40}?)(?:\s+(?:system|module|component|feature|process|cycle|operation))?$",
            r"(?:analy[sz]e|investigate|examine|check|review)\s+(?:the\s+)?([a-zA-Z0-9][a-zA-Z0-9\s_-]{1,40}?)(?:\s+(?:system|code|logs|errors|issues))?$",
            r"analysier\w*\s+(?:die\s+|den\s+|das\s+)?([A-Za-zÄÖÜäöüß0-9][A-Za-zÄÖÜäöüß0-9\s_-]{1,40})",
            r"(?:learn|study|research|explore|figure\s+out)\s+(?:about\s+)?(?:the\s+)?([a-zA-Z0-9][a-zA-Z0-9\s_-]{1,40})$",
            r"(?:deploy|release|ship|push)\s+(?:the\s+)?([a-zA-Z0-9][a-zA-Z0-9\s_-]{1,40}?)(?:\s+(?:to\s+production|to\s+staging|live))?$",
            r"(?:monitor|watch|observe|track)\s+(?:the\s+)?([a-zA-Z0-9][a-zA-Z0-9\s_-]{1,40}?)(?:\s+(?:performance|status|health))?$",
            r"(?:validate|verify|document|predict)\s+(?:the\s+)?([a-zA-Z0-9][a-zA-Z0-9\s_-]{1,40})$",
            r"(?:ask|tell|get|have|frage|sag)\s+[A-Za-z0-9\s,]+?\s+to\s+(?:fix|analy[sz]e|improve|review|check|handle|help(?:\s+with)?|debug|optimize)\s+(?:the\s+|with\s+(?:the\s+)?)?([a-zA-Z0-9][a-zA-Z0-9\s_-]{1,40})",
            r"(?:help\s+with|on)\s+(?:the\s+)?([a-zA-Z0-9][a-zA-Z0-9\s_-]{1,40})",
            r"\b(dashboard|api|database|frontend|backend|authentication(?:\s+bug)?|login(?:\s+flow)?)\b",
        ]

        # Multi-agent: "ask John and Mary to ..." / "lass John und Mary ..."
        self._multi_agent_re = re.compile(
            r"^(?:ask|tell|have|get|let|lass)\s+"
            r"([A-Za-z][A-Za-z0-9_-]{2,20}(?:\s*(?:,|and|und|&)\s*[A-Za-z][A-Za-z0-9_-]{2,20})+)"
            r"\s+(?:to\s+|zusammenarbeit|work\s+together|team\s+up|collaborat)",
            re.IGNORECASE,
        )

    def normalize(self, text: str) -> str:
        """Lowercase, collapse space, strip polite and /swarm wrappers."""
        text = re.sub(r"\s+", " ", text.strip())
        text = _POLITE_PREFIX.sub("", text, count=1)
        text = _SWARM_PREFIX.sub("", text, count=1)
        return text.strip()

    def parse_command(self, text: str) -> ParsedCommand:
        """Parse natural language command into structured format."""
        raw = text.strip()
        raw_lower = raw.lower()
        normalized = self.normalize(raw)

        multi = self._try_multi_agent(normalized, raw_lower)
        if multi:
            return multi

        # Match agent-switch against original and normalized (covers /ask and polite "get Sarah")
        for candidate in (raw_lower, normalized):
            for pattern in self.patterns[CommandType.AGENT_SWITCH]:
                match = re.search(pattern, candidate, re.IGNORECASE)
                if match:
                    return self._build_command(
                        CommandType.AGENT_SWITCH, candidate, match, raw_lower, normalized
                    )

        for cmd_type, patterns in self.patterns.items():
            if cmd_type == CommandType.AGENT_SWITCH:
                continue
            for pattern in patterns:
                match = re.search(pattern, normalized, re.IGNORECASE)
                if match:
                    return self._build_command(cmd_type, normalized, match, raw_lower, normalized)

        return ParsedCommand(
            command_type=CommandType.CUSTOM,
            parameters={"raw": raw_lower},
            confidence=0.1,
            raw_text=raw_lower,
            normalized_text=normalized,
        )

    def _try_multi_agent(self, normalized: str, raw_lower: str) -> Optional[ParsedCommand]:
        match = self._multi_agent_re.search(normalized)
        if not match:
            return None
        agents = self._split_agent_list(match.group(1))
        if len(agents) < 2:
            return None
        remainder = normalized[match.end():].strip()
        inner = self._infer_inner_command(remainder) or CommandType.COLLABORATE
        target = self._extract_target(normalized) or self._clean_target(remainder)
        params = self._extract_parameters(normalized, CommandType.COLLABORATE)
        params["coordination_mode"] = params.get("coordination_mode") or "parallel"
        params["agents"] = agents
        return ParsedCommand(
            command_type=CommandType.COLLABORATE,
            target=target,
            parameters=params,
            agent_name=agents[0],
            agents=agents,
            inner_command=inner,
            confidence=0.85,
            raw_text=raw_lower,
            normalized_text=normalized,
        )

    def _build_command(
        self,
        cmd_type: CommandType,
        matched_text: str,
        match: re.Match,
        raw_lower: str,
        normalized: str,
    ) -> ParsedCommand:
        target = self._extract_target(normalized)
        agent_name = None
        agents: List[str] = []
        inner = None

        if cmd_type == CommandType.AGENT_SWITCH:
            agent_name = self._extract_agent_name(matched_text, match)
            if agent_name:
                agents = [agent_name]
            remainder = matched_text[match.end():].strip()
            inner = self._infer_inner_command(remainder)
            if not target:
                target = self._extract_target(remainder) or self._clean_target(remainder)
        elif cmd_type == CommandType.COLLABORATE:
            agents = self._extract_mentioned_agents(normalized)
            if agents:
                agent_name = agents[0]
            inner = self._infer_inner_command(normalized)

        parameters = self._extract_parameters(normalized, cmd_type)
        # Urgency may have been stripped during normalize — still record it
        if any(p in raw_lower for p in ("urgent", "asap", "immediately", "dringend", "sofort")):
            parameters.setdefault("priority", "high")
        if agents:
            parameters["agents"] = agents
        if inner:
            parameters["inner_command"] = inner.value

        confidence = self._calculate_confidence(normalized, cmd_type, match)
        if cmd_type == CommandType.AGENT_SWITCH and agent_name in self.known_agents:
            confidence = min(confidence + 0.15, 1.0)

        return ParsedCommand(
            command_type=cmd_type,
            target=target,
            parameters=parameters,
            agent_name=agent_name,
            agents=agents,
            inner_command=inner,
            confidence=confidence,
            raw_text=raw_lower,
            normalized_text=normalized,
        )

    def _split_agent_list(self, blob: str) -> List[str]:
        names = []
        for part in _AGENT_SPLIT.split(blob):
            name = part.strip().lower()
            if name in self.known_agents:
                names.append(name)
        # unique, stable order
        seen = set()
        unique = []
        for n in names:
            if n not in seen:
                seen.add(n)
                unique.append(n)
        return unique

    def _extract_mentioned_agents(self, text: str) -> List[str]:
        found = []
        for agent in self.known_agents:
            if re.search(rf"\b{re.escape(agent)}\b", text, re.IGNORECASE):
                found.append(agent)
        return found

    def _infer_inner_command(self, text: str) -> Optional[CommandType]:
        if not text:
            return None
        for pattern, cmd_type in _INNER_ACTIONS:
            if pattern.search(text):
                return cmd_type
        return None

    def _clean_target(self, text: str) -> Optional[str]:
        if not text:
            return None
        text = _FILLER_WORDS.sub("", text).strip(" .!?")
        text = re.sub(
            r"^(?:fix|analy[sz]e|improve|review|check|handle|help with|debug|optimize|learn about)\s+",
            "",
            text,
            flags=re.IGNORECASE,
        ).strip()
        if len(text) > 2:
            return text[:80]
        return None

    def _extract_target(self, text: str) -> Optional[str]:
        for pattern in self.target_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                target = _FILLER_WORDS.sub("", match.group(1)).strip()
                target = re.sub(
                    r"\s+(?:in parallel|gleichzeitig|and suggest fixes|und schlage fixes vor)$",
                    "",
                    target,
                    flags=re.IGNORECASE,
                ).strip()
                target_l = target.lower()
                if len(target) > 2 and target_l not in self._command_verbs:
                    return target
        return None

    def _extract_agent_name(self, text: str, match: re.Match) -> Optional[str]:
        if match.groups():
            potential_agent = match.group(1).strip().lower()
            if potential_agent in self.known_agents or (2 < len(potential_agent) < 20):
                return potential_agent
        return None

    def _extract_parameters(self, text: str, cmd_type: CommandType) -> Dict[str, Any]:
        params: Dict[str, Any] = {}

        if any(p in text for p in ("parallel", "at the same time", "gleichzeitig", "in parallel")):
            params["parallel"] = True
            params["coordination_mode"] = "parallel"
        elif any(p in text for p in ("one after another", "sequentially", "nacheinander")):
            params["coordination_mode"] = "sequential"
        elif any(p in text for p in ("pair", "together", "gemeinsam", "collaborate")):
            params["coordination_mode"] = "pair"

        if any(p in text for p in ("urgent", "asap", "immediately", "dringend", "sofort")):
            params["priority"] = "high"
        elif any(p in text for p in ("low priority", "whenever", "later", "später")):
            params["priority"] = "low"

        if any(p in text for p in ("careful", "slowly", "thoroughly", "gründlich", "sorgfältig")):
            params["thorough"] = True

        if cmd_type == CommandType.IMPROVE:
            if "auto" in text or "automatic" in text:
                params["auto_deploy"] = True
        elif cmd_type == CommandType.ANALYZE:
            if "deep" in text or "thorough" in text or "gründlich" in text:
                params["deep_analysis"] = True
            if "suggest" in text or "recommend" in text or "vorschlag" in text:
                params["suggest_fixes"] = True
        elif cmd_type == CommandType.LEARN:
            if "quick" in text or "fast" in text:
                params["quick_learning"] = True
            if "hands-on" in text or "practical" in text:
                params["practical_learning"] = True
        elif cmd_type == CommandType.COLLABORATE:
            params.setdefault("coordination_mode", "parallel")

        return params

    def _calculate_confidence(self, text: str, cmd_type: CommandType, match: re.Match) -> float:
        confidence = 0.5
        matched = match.group()
        if matched.strip() == text.strip():
            confidence += 0.3
        elif text.startswith(matched.strip()):
            confidence += 0.15
        if any(word in text for word in ("swarm", "please", "bitte")):
            confidence += 0.1
        if text.endswith((".", "?", "!")):
            confidence += 0.1
        return min(confidence, 1.0)

    def validate_agent_switch(self, command: ParsedCommand) -> bool:
        """
        Validate agent switching commands to prevent accidental triggers.

        Exact-match lookup on known_agents. Polite wrappers are allowed after
        normalize() so "can you please get Sarah to ..." is valid.
        """
        if command.command_type != CommandType.AGENT_SWITCH:
            return True

        source = (command.normalized_text or command.raw_text).lower()
        raw = command.raw_text.lower()

        explicit_start_patterns = [
            r"^/ask\s+",
            r"^ask\s+",
            r"^tell\s+",
            r"^switch\s+to\s+",
            r"^change\s+to\s+",
            r"^talk\s+to\s+",
            r"^get\s+",
            r"^have\s+",
            r"^assign\s+",
            r"^hand\s+",
            r"^route\s+",
            r"^frage\s+",
            r"^sag\s+",
            r"^übergib\s+",
        ]

        starts_with_explicit = any(
            re.match(pattern, source) or re.match(pattern, raw)
            for pattern in explicit_start_patterns
        )

        valid_agent = (
            command.agent_name
            and command.agent_name.strip().lower() in self.known_agents
        )

        has_to_after_agent = " to " in source or " to " in raw
        is_ask_command = source.startswith(("/ask ", "ask ")) or raw.startswith(("/ask ", "ask "))
        is_assign_like = bool(re.match(r"^(?:assign|hand|route|übergib|switch to|change to|talk to)", source))

        if not starts_with_explicit or not valid_agent:
            return False
        if is_ask_command or is_assign_like:
            return True
        return has_to_after_agent

    def format_response(self, command: ParsedCommand) -> str:
        """Format parsed command for user confirmation"""
        if command.command_type == CommandType.AGENT_SWITCH:
            inner = f" ({command.inner_command.value})" if command.inner_command else ""
            return f"🔄 Switching to {command.agent_name.title()} to handle: {command.target or 'task'}{inner}"

        if command.command_type == CommandType.COLLABORATE:
            names = ", ".join(a.title() for a in command.agents) if command.agents else "the team"
            inner = f" → {command.inner_command.value}" if command.inner_command else ""
            return f"🤝 Coordinating {names} on {command.target or 'task'}{inner}"

        if command.command_type == CommandType.CUSTOM:
            return f"❓ Custom command: {command.raw_text}"

        action_map = {
            CommandType.STATUS: "📊 Getting status",
            CommandType.START: "🚀 Starting",
            CommandType.STOP: "⏹️ Stopping",
            CommandType.ANALYZE: "🔍 Analyzing",
            CommandType.IMPROVE: "⚡ Improving",
            CommandType.LEARN: "🧠 Learning about",
            CommandType.FIX: "🔧 Fixing",
            CommandType.DEPLOY: "🚢 Deploying",
            CommandType.MONITOR: "👁️ Monitoring",
            CommandType.PREDICT: "🔮 Predicting",
            CommandType.OPTIMIZE: "⚙️ Optimizing",
            CommandType.VALIDATE: "✅ Validating",
            CommandType.DEBUG: "🪲 Debugging",
            CommandType.DOCUMENT: "📝 Documenting",
        }
        action = action_map.get(command.command_type, "🤖 Processing")
        target = f" {command.target}" if command.target else ""
        return f"{action}{target}"


def parse_swarm_command(text: str) -> ParsedCommand:
    """Quick parse function for swarm commands"""
    parser = SwarmCommandParser()
    return parser.parse_command(text)


def test_command_parser():
    """Test the command parser with various inputs"""
    parser = SwarmCommandParser()

    test_commands = [
        "swarm status",
        "/swarm improve the dashboard",
        "start improving the dashboard",
        "ask John to fix the authentication bug",
        "ask John and Mary to fix the auth bug in parallel",
        "can you please get Sarah to help with testing",
        "swarm analyze recent errors and suggest fixes",
        "run learning cycle for database optimization",
        "deploy the new feature to production",
        "monitor the system performance",
        "stop the current operation",
        "switch to analyst to review the code",
        "can you please make the api faster",
        "analysiere die aktuellen Fehler",
        "lass John und Mary zusammenarbeiten am dashboard",
    ]

    print("🧠 Testing Swarm Command Parser")
    print("=" * 50)

    for cmd in test_commands:
        parsed = parser.parse_command(cmd)
        print(f"\nInput:  {cmd}")
        print(f"Parsed: {parsed.command_type.value}")
        print(f"Target: {parsed.target}")
        print(f"Agent:  {parsed.agent_name}")
        print(f"Agents: {parsed.agents}")
        print(f"Inner:  {parsed.inner_command.value if parsed.inner_command else None}")
        print(f"Conf:   {parsed.confidence:.2f}")
        print(f"Resp:   {parser.format_response(parsed)}")


if __name__ == "__main__":
    test_command_parser()
