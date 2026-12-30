# Master Sommelier Telegram Bot - Benutzerhandbuch
# Master Sommelier Telegram Bot - User Manual

**Version:** 2.0 | **Sprachen:** DE / EN | **Stand:** März 2026

---

## 📋 INHALTSVERZEICHNIS / TABLE OF CONTENTS

1. [Schnellstart / Quick Start](#schnellstart--quick-start)
2. [Zugriff & Sicherheit / Access & Security](#zugriff--sicherheit--access--security)
3. [Befehls-Referenz / Command Reference](#befehls-referenz--command-reference)
4. [Hall of Agents - Agenten-System](#hall-of-agents---agenten-system)
5. [Sandbox Skills & Validierung](#sandbox-skills--validierung)
6. [Arbeitsabläufe / Workflows](#arbeitsabläufe--workflows)
7. [Fehlerbehebung / Troubleshooting](#fehlerbehebung--troubleshooting)
8. [Verantwortlichkeiten im Framework](#verantwortlichkeiten-im-framework)

---

## 🚀 SCHNELLSTART / QUICK START

### Deutsch

**Schritt 1: Bot starten**
```bash
# Alte Prozesse beenden
pkill -f 'python.*telegram_sommelier.py'

# Bot starten
python bots/telegram_sommelier.py
```

**Schritt 2: In Telegram suchen**
- Suchen Sie nach: `@MasterSommelierBot`
- Oder direkt Link: `t.me/MasterSommelierBot`

**Schritt 3: Erste Befehle**
```
/start     → Willkommensnachricht & System-Info
/status    → Aktuelle Metriken anzeigen
/help      → Alle Befehle auflisten
/agents    → Verfügbare Agenten anzeigen
```

### English

**Step 1: Start the Bot**
```bash
# Kill existing processes
pkill -f 'python.*telegram_sommelier.py'

# Start bot
python bots/telegram_sommelier.py
```

**Step 2: Find in Telegram**
- Search for: `@MasterSommelierBot`
- Or direct link: `t.me/MasterSommelierBot`

**Step 3: First Commands**
```
/start     → Welcome message & system info
/status    → Show current metrics
/help      → List all commands
/agents    → Show available agents
```

---

## 🔐 ZUGRIFF & SICHERHEIT / ACCESS & SECURITY

### Deutsch

#### Option A: Öffentlicher Zugriff (Empfohlen für Demos)
```python
# In telegram_sommelier.py - Kein Passwort erforderlich
# Bereits implementiert: Jeder kann /start verwenden
```

**Vorteile:**
- ✅ Schnelle Demo für Stakeholder
- ✅ Einfacher Zugang für Team-Mitglieder
- ✅ Keine Passwort-Barrieren

**Risiken:**
- ⚠️ Jeder mit Link kann zugreifen
- ⚠️ Keine Nutzer-Authentifizierung
- ⚠️ Empfindliche Daten nicht schützen

#### Option B: Passwort-Schutz (Empfohlen für Produktion)

**Implementierung:**
```python
# config/access_control.json erstellen:
{
  "mode": "password_protected",
  "password_hash": "SHA256_HASH_HERE",
  "allowed_users": [123456789, 987654321],
  "features": {
    "public_status": true,      # /status für alle
    "protected_swarm": true,    # /swarm nur mit Passwort
    "protected_brief": true     # /brief nur mit Passwort
  }
}
```

**Verwendung:**
```
/login PASSWORT  → Authentifizierung
/logout          → Abmeldung
/whoami          → Zeigt aktuellen Nutzer
```

### English

#### Option A: Public Access (Recommended for Demos)
```python
# In telegram_sommelier.py - No password required
# Already implemented: Anyone can use /start
```

**Advantages:**
- ✅ Quick demo for stakeholders
- ✅ Easy access for team members
- ✅ No password barriers

**Risks:**
- ⚠️ Anyone with link can access
- ⚠️ No user authentication
- ⚠️ Sensitive data not protected

#### Option B: Password Protection (Recommended for Production)

**Implementation:**
```python
# Create config/access_control.json:
{
  "mode": "password_protected",
  "password_hash": "SHA256_HASH_HERE",
  "allowed_users": [123456789, 987654321],
  "features": {
    "public_status": true,      # /status for everyone
    "protected_swarm": true,    # /swarm password only
    "protected_brief": true     # /brief password only
  }
}
```

**Usage:**
```
/login PASSWORD  → Authentication
/logout          → Sign out
/whoami          → Show current user
```

---

## 📚 BEFEHLS-REFERENZ / COMMAND REFERENCE

### 🎯 Kernbefehle / Core Commands

| Befehl | DE Beschreibung | EN Description | Zugang |
|--------|----------------|----------------|--------|
| `/start` | Willkommensnachricht | Welcome message | Öffentlich |
| `/help` | Alle Befehle anzeigen | Show all commands | Öffentlich |
| `/status` | System-Metriken | System metrics | Öffentlich |
| `/agents` | Hall of Agents | Hall of Agents | Öffentlich |

### 🤖 Agenten-Befehle / Agent Commands

| Befehl | Syntax | DE Zweck | EN Purpose |
|--------|--------|----------|------------|
| `/ask` | `/ask [Agent] Frage` | Agenten befragen | Query agent |
| `/switch` | `/switch [AgentHandle]` | Standard-Agent wechseln | Change default agent |
| `/swarm` | `/swarm [Ziel]` | Swarm für Aufgabe starten | Start swarm for task |
| `/analyze` | `/analyze [Text]` | Chat analysieren | Analyze chat |
| `/batch` | `/batch` | Mehrere Nachrichten | Batch messages |
| `/brief` | `/brief` | Täglicher Brief | Daily brief |

### 🔧 Verwaltungsbefehle / Management Commands

| Befehl | DE | EN |
|--------|----|----|
| `/skills` | Zeigt Skill-Status | Show skill status |
| `/validate` | Agent validieren | Validate agent |
| `/train` | Skill trainieren | Train skill |

---

## 🏛️ HALL OF AGENTS - AGENTEN-SYSTEM

### Deutsch

#### Konzept
Das "Hall of Agents" ist Ihr Team spezialisierter KI-Agenten. Jeder Agent hat:
- **Spezialisierung:** Einzigartige Fähigkeiten
- **Skill-Level:** Sandbox-validierte Kompetenzen
- **Verfügbarkeit:** 24/7 über Telegram

#### Verfügbare Agenten

```
👤 Sommelier (Standard)
   Handle: @Sommelier
   Skills: Telegram-Bot, Swarm-Orchestrierung
   Status: ✅ Validated

👤 John
   Handle: @John  
   Skills: Kreatives Schreiben, Kommunikation
   Status: 🟡 Practicing

👤 Architect
   Handle: @Architect
   Skills: Code-Architektur, System-Design
   Status: 🟡 Practicing

👤 Analyst
   Handle: @Analyst
   Skills: Recherche, Daten-Analyse
   Status: 🟡 Practicing
```

#### Agenten wechseln

**Temporär (einmalig):**
```
/ask John Schreibe mir eine E-Mail
```
→ Nutzt John nur für diese Anfrage

**Dauerhaft (Standard):**
```
/switch John
/ask Schreibe mir eine E-Mail
```
→ John ist jetzt Ihr Standard-Agent

### English

#### Concept
The "Hall of Agents" is your team of specialized AI agents. Each agent has:
- **Specialization:** Unique capabilities
- **Skill Level:** Sandbox-validated competencies  
- **Availability:** 24/7 via Telegram

#### Available Agents

```
👤 Sommelier (Default)
   Handle: @Sommelier
   Skills: Telegram Bot, Swarm Orchestration
   Status: ✅ Validated

👤 John
   Handle: @John
   Skills: Creative Writing, Communication
   Status: 🟡 Practicing

👤 Architect
   Handle: @Architect
   Skills: Code Architecture, System Design
   Status: 🟡 Practicing

👤 Analyst
   Handle: @Analyst
   Skills: Research, Data Analysis
   Status: 🟡 Practicing
```

#### Switching Agents

**Temporary (one-time):**
```
/ask John Write me an email
```
→ Uses John only for this query

**Permanent (default):**
```
/switch John
/ask Write me an email
```
→ John is now your default agent

---

## 🧪 SANDBOX SKILLS & VALIDIERUNG

### Deutsch

#### Was sind Sandbox Skills?

Sandbox Skills sind **validierte Fähigkeiten**, die ein Agent haben muss:

1. **Skill-Definition:** Was kann der Agent?
2. **Test-Funktion:** Wie wird es geprüft?
3. **Level:** Novice → Practicing → Competent → Mastered
4. **Validierung:** Letzter Test-Status

#### Skill-Level

| Level | Emoji | Bedeutung |
|-------|-------|-----------|
| Novice | 🔴 | Nicht getestet |
| Practicing | 🟡 | In Ausbildung |
| Competent | 🟢 | Validated & bereit |
| Mastered | 💎 | Experte |

#### Wie funktioniert Validierung?

```
1. Nutzer: "/ask John Schreibe E-Mail"

2. System prüft:
   - Hat John "creative_writing" Skill?
   - Level = Competent oder Mastered?
   → JA: Ausführung
   → NEIN: Warnung + Vorschlag

3. Bei fehlenden Skills:
   "⚠️ John needs skill training: creative_writing
    💡 Tip: Run sandbox test first"
```

#### Proaktive Skill-Vorschläge

Das System erkennt automatisch, welche Skills nützlich wären:

| Eingabe | Erkannter Intent | Skill-Vorschlag |
|---------|-----------------|-----------------|
| "write email" | Kommunikation | 💡 creative_writing |
| "design system" | Architektur | 💡 code_architecture |
| "research topic" | Analyse | 💡 research_analysis |
| "deploy bot" | Deployment | 💡 telegram_bot_deployment |

### English

#### What are Sandbox Skills?

Sandbox Skills are **validated capabilities** an agent must have:

1. **Skill Definition:** What can the agent do?
2. **Test Function:** How is it verified?
3. **Level:** Novice → Practicing → Competent → Mastered
4. **Validation:** Last test status

#### Skill Levels

| Level | Emoji | Meaning |
|-------|-------|---------|
| Novice | 🔴 | Not tested |
| Practicing | 🟡 | In training |
| Competent | 🟢 | Validated & ready |
| Mastered | 💎 | Expert |

#### How Validation Works

```
1. User: "/ask John Write an email"

2. System checks:
   - Does John have "creative_writing" skill?
   - Level = Competent or Mastered?
   → YES: Execute
   → NO: Warning + suggestion

3. For missing skills:
   "⚠️ John needs skill training: creative_writing
    💡 Tip: Run sandbox test first"
```

#### Proactive Skill Suggestions

The system automatically recognizes which skills would be useful:

| Input | Detected Intent | Skill Suggestion |
|-------|----------------|------------------|
| "write email" | Communication | 💡 creative_writing |
| "design system" | Architecture | 💡 code_architecture |
| "research topic" | Analysis | 💡 research_analysis |
| "deploy bot" | Deployment | 💡 telegram_bot_deployment |

---

## 🔄 ARBEITSABLÄUFE / WORKFLOWS

### Workflow 1: Erste Nutzung (Onboarding)

```
[START]
   ↓
/start → Zeigt Mission, Werte, Produkte
   ↓
/status → System-Health prüfen
   ↓
/agents → Verfügbare Agenten ansehen
   ↓
/switch [Agent] → Standard wählen
   ↓
/ask [Frage] → Erste Anfrage testen
   ↓
[MISSION ACCOMPLISHED]
```

### Workflow 2: Tägliche Nutzung

```
Morgen:
  /brief → Täglicher Strategie-Brief

Tagsüber:
  /ask → Schnelle Fragen
  /swarm → Komplexe Aufgaben
  /analyze → Chat-Analyse

Abend:
  /status → Tagesabschluss
```

### Workflow 3: Chat-Analyse (Multi-Message)

```
[Nachrichten weiterleiten]
   ↓
Nachricht 1 → Weiterleiten an Bot
Nachricht 2 → Weiterleiten an Bot
Nachricht 3 → Weiterleiten an Bot
   ↓
/batch → Analysiert alle 3
   ↓
/swarm → Auf Ergebnisse reagieren
```

### Workflow 4: Agent-Entwicklung (Training)

```
[Agent hat neuen Skill]
   ↓
/sandbox → Skill testen
   ↓
/validate [Agent] → Prüfen
   ↓
[VALIDATED] oder [NEEDS_TRAINING]
   ↓
/update_skills.json → Status aktualisieren
   ↓
[Agent bereit für Produktion]
```

---

## 🔧 FEHLERBEHEBUNG / TROUBLESHOOTING

### Deutsch

#### Problem: "Bot läuft bereits" / Conflict Error

**Symptom:**
```
❌ Conflict error: Another bot instance is already running
```

**Lösung:**
```bash
# Alle Prozesse beenden
pkill -f 'python.*telegram_sommelier.py'

# Oder gezielt:
ps aux | grep telegram_sommelier
kill <PID>

# Dann neu starten
python bots/telegram_sommelier.py
```

#### Problem: Import Error (decision_framework)

**Symptom:**
```
ModuleNotFoundError: No module named 'src.core.decision_framework'
```

**Lösung:**
```bash
# Im Projekt-Verzeichnis ausführen:
cd /Users/johannesschreiber/PycharmProjects/PythonProject10
python bots/telegram_sommelier.py

# Oder PYTHONPATH setzen:
export PYTHONPATH="/Users/johannesschreiber/PycharmProjects/PythonProject10:$PYTHONPATH"
```

#### Problem: Skill nicht gefunden

**Symptom:**
```
⚠️ Agent needs skill training: xyz
```

**Lösung:**
```bash
# Skill-Status prüfen
cat config/agent_skills.json

# Sandbox-Test für Skill
python -c "from sandbox.knowledge_skills import SandboxKnowledgeGainer; g = SandboxKnowledgeGainer(); print(g.evaluate_all_skills())"

# Oder Skill-Level manuell updaten (für Testing)
```

### English

#### Problem: "Bot already running" / Conflict Error

**Symptom:**
```
❌ Conflict error: Another bot instance is already running
```

**Solution:**
```bash
# Kill all processes
pkill -f 'python.*telegram_sommelier.py'

# Or targeted:
ps aux | grep telegram_sommelier
kill <PID>

# Then restart
python bots/telegram_sommelier.py
```

#### Problem: Import Error (decision_framework)

**Symptom:**
```
ModuleNotFoundError: No module named 'src.core.decision_framework'
```

**Solution:**
```bash
# Run from project directory:
cd /Users/johannesschreiber/PycharmProjects/PythonProject10
python bots/telegram_sommelier.py

# Or set PYTHONPATH:
export PYTHONPATH="/Users/johannesschreiber/PycharmProjects/PythonProject10:$PYTHONPATH"
```

#### Problem: Skill not found

**Symptom:**
```
⚠️ Agent needs skill training: xyz
```

**Solution:**
```bash
# Check skill status
cat config/agent_skills.json

# Run sandbox test for skill
python -c "from sandbox.knowledge_skills import SandboxKnowledgeGainer; g = SandboxKnowledgeGainer(); print(g.evaluate_all_skills())"

# Or manually update skill level (for testing)
```

---

## 👥 VERANTWORTLICHKEITEN IM FRAMEWORK

### Deutsch

#### Wer kümmert sich um was?

| Komponente | Verantwortlich | Aufgabe |
|------------|----------------|---------|
| **TelegramSommelierBot** | 🤖 System | Bot-Lifecycle, Handler-Registrierung |
| **AgentSkillValidator** | 🧠 Integration | Skill-Validierung, Sandbox-Tests |
| **Hall of Agents** | 👥 Agent-Team | Spezialisierte Fähigkeiten, Ausführung |
| **SandboxKnowledgeGainer** | 🧪 Testing | Skill-Definitionen, Test-Funktionen |
| **config/agent_skills.json** | 📊 Daten | Skill-Status, Validierungs-Tracking |
| **SwarmOrchestrator** | 🐝 Orchestration | Multi-Agent Koordination |

#### Zuständigkeiten pro Befehl

```
/start, /help, /status
  → TelegramSommelierBot (direkt)

/agents, /switch
  → AgentProfile Loader
  → AgentSkillValidator (Skill-Status)

/ask [Agent] [Frage]
  → AgentSkillValidator (prüft Skills)
  → [Agent] (führt aus, falls validiert)
  → Sandbox (Skill-Test bei Bedarf)

/swarm [Ziel]
  → SwarmOrchestrator (R→P→E→V Flow)
  → ResearchAgent → PlanningAgent → ExecutionAgent → ValidationAgent

/analyze, /batch
  → Chat-Kollektor
  → SwarmOrchestrator (Analyse)
  → Result Formatter

/brief
  → Metrics Collector
  → DecisionFramework (Analyse)
  → Strategic Brief Generator
```

### English

#### Who is responsible for what?

| Component | Responsible | Task |
|-----------|-------------|------|
| **TelegramSommelierBot** | 🤖 System | Bot lifecycle, handler registration |
| **AgentSkillValidator** | 🧠 Integration | Skill validation, sandbox tests |
| **Hall of Agents** | 👥 Agent Team | Specialized capabilities, execution |
| **SandboxKnowledgeGainer** | 🧪 Testing | Skill definitions, test functions |
| **config/agent_skills.json** | 📊 Data | Skill status, validation tracking |
| **SwarmOrchestrator** | 🐝 Orchestration | Multi-agent coordination |

#### Responsibilities per Command

```
/start, /help, /status
  → TelegramSommelierBot (direct)

/agents, /switch
  → AgentProfile Loader
  → AgentSkillValidator (skill status)

/ask [Agent] [Question]
  → AgentSkillValidator (checks skills)
  → [Agent] (executes if validated)
  → Sandbox (skill test if needed)

/swarm [Objective]
  → SwarmOrchestrator (R→P→E→V Flow)
  → ResearchAgent → PlanningAgent → ExecutionAgent → ValidationAgent

/analyze, /batch
  → Chat Collector
  → SwarmOrchestrator (analysis)
  → Result Formatter

/brief
  → Metrics Collector
  → DecisionFramework (analysis)
  → Strategic Brief Generator
```

---

## 📊 SYSTEM-ARCHITEKTUR

### Datenfluss / Data Flow

```
[User in Telegram]
       ↓
[Telegram API]
       ↓
[TelegramSommelierBot]
       ↓
+------------------+     +------------------+
| Command Handler  |---->| Skill Validator  |
+------------------+     +------------------+
       ↓                         ↓
[Direct Response]          [Skill Check]
       ↓                         ↓
[User] ←←←←←←←←←←←← [Agent Execution]
                              ↓
                        [Sandbox Test]
                              ↓
                        [Decision Record]
```

### Konfigurations-Dateien / Configuration Files

| Datei | Zweck | Format |
|-------|-------|--------|
| `config/agents.json` | Agent-Profile | JSON Array |
| `config/agent_skills.json` | Skill-Status | JSON Object |
| `config/aios_context.json` | System-Kontext | JSON Object |
| `.env` | Secrets (Token) | Environment |

---

## 🎯 NÄCHSTE SCHRITTE / NEXT STEPS

### Deutsch

1. **Bot starten:** `python bots/telegram_sommelier.py`
2. **In Telegram testen:** `/start`, `/agents`, `/ask`
3. **Skills validieren:** Fehlende Skills identifizieren
4. **Zugriff einrichten:** Public oder Password-Protected?
5. **Team einladen:** Link teilen oder Passwort vergeben

### English

1. **Start bot:** `python bots/telegram_sommelier.py`
2. **Test in Telegram:** `/start`, `/agents`, `/ask`
3. **Validate skills:** Identify missing skills
4. **Setup access:** Public or Password-Protected?
5. **Invite team:** Share link or assign password

---

## 📞 SUPPORT

**Bei Problemen:**
1. Log-Dateien prüfen: `logs/telegram_bot.log`
2. Status prüfen: `/status` in Telegram
3. Debug-Modus: `DEBUG=1 python bots/telegram_sommelier.py`

**For issues:**
1. Check log files: `logs/telegram_bot.log`
2. Check status: `/status` in Telegram
3. Debug mode: `DEBUG=1 python bots/telegram_sommelier.py`

---

**Ende des Handbuchs / End of Manual**

*Master Sommelier AI - Your Agentic System Interface*
