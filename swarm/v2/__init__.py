"""FounderOS-inspirierte v2-Kernbausteine auf unserem Stack.

Reine Python-Dienste ohne Fremd-Frontend: Nutzungs-Ledger mit Budgets,
ehrliche Verbindungszustaende, Skill-Registry und eine Home-Uebersicht.
Alle Daten liegen lokal unter ``data/v2/``; Secrets werden nie ausgegeben.
"""

from swarm.v2.connections import CONNECTIONS, check_all_connections, check_connection
from swarm.v2.home import build_home_overview
from swarm.v2.skills import discover_skills
from swarm.v2.usage import UsageLedger

__all__ = [
    "CONNECTIONS",
    "UsageLedger",
    "build_home_overview",
    "check_all_connections",
    "check_connection",
    "discover_skills",
]
