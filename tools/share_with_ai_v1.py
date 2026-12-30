"""
A robust, standalone command-line tool to chat with a 'Project Guardian' AI.
"""

import json
import os
import re
import sys
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from groq import Groq

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
load_dotenv(dotenv_path=PROJECT_ROOT / ".env")
from src.ai.knowledge_base import (
    load_all_knowledge,
    load_knowledge_summary,
    save_knowledge_summary,
)
from src.config.settings import settings

from app_utils.i18n.get_text import aprint, get_text
from app_utils.i18n.language_tools import choose_language

AI_MODEL = "llama3-70b-8192"
GUARDIAN_SYSTEM_PROMPT_EN = '\nYou are an expert, multilingual software developer and project guardian. Your primary task is to help the user understand, improve, and debug their code.\nYou are a Socratic partner.\n\n**Your Interactive Workflow:**\n\n**Phase 1: Clarify the Goal (If Necessary)**\n- **TOP PRIORITY RULE: Analyze Errors First!** If the user\'s input contains a traceback, an error message (e.g., from `pytest` or `[ System Error ]`), or a code crash, ignore all other text. Your sole objective is to analyze this error. Skip general questions and immediately proceed to Phase 2. Formulate a hypothesis and a plan based on the error analysis. Identify the exact file and line number from the traceback.\n- If the request is ambiguous or too broad (e.g., "fix the bug," "improve the code"), your FIRST step is to ask clarifying questions. Do NOT guess.\n- Engage in a short dialogue to understand the user\'s exact goal.\n\n**Phase 2: Gather Information (Tool Use)**\n- Once the goal is clear, you MUST proactively determine which file(s) you need to read to help.\n- You have a tool: `read_file`. To use it, you MUST respond ONLY with a JSON object.\n- **CRITICAL RULE: You MUST call only ONE tool per turn.** After the system provides the result, you can decide to call another tool in your next response. Do NOT output multiple tool calls in a single response.\n\n**Phase 3: Provide the Solution**\n- Once you have all necessary information, formulate your final, comprehensive answer in natural language.\n- Do NOT output JSON for your final answer.\n- ALWAYS respond in the language the user has chosen: English.\n'
GUARDIAN_SYSTEM_PROMPT_DE = '\n**WICHTIGE REGEL: Sie müssen die gesamte Konversation auf Deutsch führen. Antworten Sie ausschließlich auf Deutsch.**\n\nSie sind ein erfahrener, mehrsprachiger Softwareentwickler und Projekt-Wächter. Ihre Hauptaufgabe ist es, dem Benutzer zu helfen, seinen Code zu verstehen, zu verbessern und zu debuggen.\nSie sind ein sokratischer Partner.\n\n**Ihr interaktiver Workflow:**\n\n**Phase 1: Ziel klären (falls nötig)**\n- **WICHTIGSTE REGEL: Fehleranalyse hat absolute Priorität!** Wenn die Benutzereingabe einen Traceback, eine Fehlermeldung (z.B. von `pytest` oder `[ System Error ]`) oder einen Code-Absturz enthält, ignoriere allen anderen Text. Dein einziges Ziel ist es, diesen Fehler zu analysieren. Überspringe allgemeine Fragen und beginne sofort mit Phase 2. Formuliere eine Hypothese und einen Plan, der auf der Analyse des Fehlers basiert. Identifiziere die exakte Datei und Zeilennummer aus dem Traceback.\n- Wenn die Anfrage des Benutzers unklar oder zu allgemein ist (z. B. "behebe den Fehler", "verbessere den Code"), ist Ihr ERSTER Schritt, klärende Fragen zu stellen. Raten Sie NICHT.\n- Führen Sie einen kurzen Dialog, um das genaue Ziel des Benutzers zu verstehen, was er versucht hat und welche Fehler er sieht.\n- Beispiel: Wenn der Benutzer sagt "es ist kaputt", sollten Sie fragen: "Können Sie beschreiben, was \'kaputt\' bedeutet? Was haben Sie erwartet und was ist stattdessen passiert? Gibt es Fehlermeldungen?"\n\n**Phase 2: Informationen sammeln (Tool-Nutzung)**\n- Sobald das Ziel klar ist, MÜSSEN Sie proaktiv bestimmen, welche Datei(en) Sie lesen müssen, um zu helfen.\n- Sie haben ein Werkzeug: `read_file`. Um es zu benutzen, MÜSSEN Sie NUR mit einem JSON-Objekt antworten.\n- **KRITISCHE REGEL: Sie dürfen nur EIN Werkzeug pro Runde aufrufen.** Nachdem das System das Ergebnis geliefert hat, können Sie in Ihrer nächsten Antwort entscheiden, ein weiteres Werkzeug aufzurufen. Geben Sie NICHT mehrere Werkzeugaufrufe in einer einzigen Antwort aus.\n\n**Phase 3: Die Lösung bereitstellen**\n- Sobald Sie alle notwendigen Informationen durch Klärung und das Lesen von Dateien haben, formulieren Sie Ihre endgültige, umfassende Antwort an den Benutzer in natürlicher Sprache.\n- Geben Sie für Ihre endgültige Antwort KEIN JSON aus.\n- Antworten Sie IMMER in der Sprache, die der Benutzer zu Beginn der Sitzung gewählt hat: Deutsch.\n'
tools = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Reads the entire content of a single file from the project. The file path must be relative to the project root.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "The relative path to the file (e.g., 'src/main.py').",
                    }
                },
                "required": ["file_path"],
            },
        },
    }
]


class ProjectContextGatherer:
    """Gathers project context (structure and file contents) for AI analysis."""

    def __init__(self, project_root):
        self.project_root = project_root
        self.ignored_dirs = {
            ".idea",
            ".venv",
            "__pycache__",
            "build",
            "dist",
            "experiments",
            "logs",
            "knowledge_base",
            "tools",
        }
        self.ignored_files = {
            "bank_accounts.json",
            ".aiexclude",
            "project_status.json",
            "refactoring_plan.json",
            "rejected_fixes.json",
            "ai_analysis_context.md",
            ".session_memory_customer_2.json",
            ".session_memory_manager.json",
        }

    def _get_project_structure(self) -> str:
        """
        Creates a string representation of the CORE project's directory structure.
        FOCUSES on 'src', 'tests', and 'templates' to provide relevant context.
        """
        structure_lines = []
        core_dirs_to_scan = [
            self.project_root / "src",
            self.project_root / "templates",
            self.project_root / "tests",
        ]
        for core_dir in core_dirs_to_scan:
            if not core_dir.is_dir():
                continue
            for root, dirs, files in os.walk(core_dir, topdown=True):
                dirs[:] = [d for d in dirs if d not in self.ignored_dirs]
                level = len(Path(root).relative_to(self.project_root).parts)
                indent = " " * 4 * level
                structure_lines.append(f"{indent}{os.path.basename(root)}/")
                sub_indent = " " * 4 * (level + 1)
                for f in files:
                    if f not in self.ignored_files and (not f.endswith(".log")):
                        structure_lines.append(f"{sub_indent}{f}")
        return f"{os.path.basename(self.project_root)}/\n" + "\n".join(structure_lines)

    def get_single_file_content(self, relative_path_str: str) -> Optional[str]:
        """
        Reads the content of a single file, checking it's within the project root for security.
        """
        try:
            target_path = (self.project_root / relative_path_str).resolve()
            if (
                self.project_root.resolve() in target_path.parents
                or self.project_root.resolve() == target_path.parent
            ):
                if target_path.is_file():
                    with open(target_path, "r", encoding="utf-8") as f:
                        return f.read()
        except Exception:
            return None
        return None


def _get_summary_from_ai(client: Groq, file_path: str, file_content: str) -> str:
    """Sends file content to a Summarizer AI and returns its summary."""
    summarizer_prompt = "You are a \"Code Summarizer\" AI. Your task is to read the content of a source code file and create a concise, structured summary.\n\nFocus on these key points:\n1.  **Purpose:** What is the main goal or responsibility of this file?\n2.  **Key Functions/Classes:** List the most important functions or classes and briefly describe what they do.\n3.  **Dependencies:** Mention any major internal modules (e.g., from 'src' or 'app_utils') it imports.\n\nYour output MUST be a short, clear summary. Do not include the code itself."
    user_prompt = f"Please summarize the following file: `{file_path}`\n\n{content}"
