# 🧠 Consult CLI - Entscheidungs-Konsultation

## 📋 Überblick

Das Consult CLI ist ein interaktives Command Line Interface für die Konsultation von AI-Agenten bei Entscheidungsfragen im Banking AI Ökosystem. Es ermöglicht dir, Experten-Empfehlungen zu erhalten, die durch den TruthValidatorAgent validiert werden.

## 🚀 Schnellstart

### CLI starten
```bash
python3 consult_cli.py
```

### Verfügbare Befehle
- `list` - Zeigt alle verfügbaren Entscheidungsfragen
- `consult <id>` - Konsultiere alle verfügbaren Agenten für Frage <id>
- `consult <id> <agent1,agent2,...>` - Konsultiere spezifische Agenten
- `summary` - Zeigt Konsultations-History
- `help` - Zeigt Hilfe
- `quit` - Beendet die CLI

### Beispiele
```bash
# Alle Fragen anzeigen
consult> list

# Frage 1 mit allen Agenten konsultieren
consult> consult 1

# Frage 1 mit spezifischen Agenten konsultieren
consult> consult 1 DevOps Dana,Architect Alice

# Konsultations-History anzeigen
consult> summary

# Hilfe anzeigen
consult> help

# CLI beenden
consult> quit
```

## 📊 Die 8 Entscheidungsfragen

### Priorität 1: Zeitplan & Scope

#### Frage 1: Welcher Implementierungs-Zeitraum ist realistisch?
**Kategorie:** Zeitplan & Scope  
**Priorität:** HIGH

**Optionen:**
- A: 8 Wochen (System Integration Vision)
- B: 4 Wochen (MoE Consultation)
- C: Hybrider Ansatz (Consult 4 Wochen, Integration 8 Wochen)

**Verfügbare Agenten:**
- DevOps Dana (Primary) - DevOps Expertise
- Architect Alice (Secondary) - Architecture Expertise
- Integration Ivy (Secondary) - Integration Expertise
- Master Sommelier (Strategic) - Strategic Planning

**Empfehlung:** Option C (Hybrider Ansatz)

---

#### Frage 2: Soll `consult` der einzige Entry Point sein?
**Kategorie:** Zeitplan & Scope  
**Priorität:** HIGH

**Optionen:**
- A: Ja - `consult` als universeller Entry Point für alle Analysen
- B: Nein - `consult` ergänzt existierende Request Classification Matrix
- C: Hybrid - `consult` für strategische Analysen, Request Matrix für operative Tasks

**Verfügbare Agenten:**
- Integration Ivy (Primary) - Integration Expertise
- Architect Alice (Secondary) - Architecture Expertise
- UX Bob (Secondary) - User Experience Expertise
- Knowledge Sommelier (Strategic) - Knowledge Discovery

**Empfehlung:** Option C (Hybrid)

---

### Priorität 2: Automatisierung & Integration

#### Frage 3: Wie synchronisieren wir die Automatisierungs-Zeiten?
**Kategorie:** Automatisierung  
**Priorität:** MEDIUM

**Optionen:**
- A: Konsolidieren auf tägliche 8:00 UTC
- B: Beibehalten unterschiedlicher Zeiten
- C: Hierarchisches Scheduling (täglich Basis, wöchentlich Deep-Dive)

**Verfügbare Agenten:**
- DevOps Dana (Primary) - DevOps Expertise
- Perf Pete (Secondary) - Performance Expertise
- Data Dana (Secondary) - Data Analytics Expertise
- Autonomous Supervisor (Strategic) - Task Scheduling

**Empfehlung:** Option C (Hierarchisches Scheduling)

---

#### Frage 4: Soll Expert Agent Team in System Integration Vision integriert werden?
**Kategorie:** Automatisierung  
**Priorität:** MEDIUM

**Optionen:**
- A: Ja - Als zentraler Intelligence Provider
- B: Nein - Nur für Consultation
- C: Hybrid - Expert Team für operative, Master Sommelier für strategische

**Verfügbare Agenten:**
- Architect Alice (Primary) - Architecture Expertise
- Integration Ivy (Secondary) - Integration Expertise
- AI Alex (Secondary) - AI/ML Expertise
- Master Sommelier (Strategic) - Strategic Planning

**Empfehlung:** Option C (Hybrid)

---

### Priorität 3: Governance

#### Frage 5: Wie positionieren wir Rule Enforcement?
**Kategorie:** Governance  
**Priorität:** HIGH

**Optionen:**
- A: Zentralisiert vor allen Actions
- B: Dezentralisiert in jedem Orchestrator
- C: Hybrid - Zentralisierte Rules, dezentralisierte Enforcement

**Verfügbare Agenten:**
- Security Sam (Primary) - Security Expertise
- Architect Alice (Secondary) - Architecture Expertise
- DevOps Dana (Secondary) - DevOps Expertise
- Master Sommelier (Strategic) - Strategic Planning

**Empfehlung:** Option C (Hybrid)

---

#### Frage 6: Soll Human Supervision bei kritischen Actions obligatorisch sein?
**Kategorie:** Governance  
**Priorität:** HIGH

**Optionen:**
- A: Ja - Alle kritischen Actions erfordern Human Approval
- B: Nein - Automatisch bei Rule Compliance
- C: Hybrid - Critical=Human, High=Auto+Monitoring, Medium/Low=Vollautomatisch

**Verfügbare Agenten:**
- Security Sam (Primary) - Security Expertise
- Architect Alice (Secondary) - Architecture Expertise
- DevOps Dana (Secondary) - DevOps Expertise
- Master Sommelier (Strategic) - Strategic Planning

**Empfehlung:** Option C (Hybrid)

---

### Priorität 4: Architektur

#### Frage 7: Soll Unified Orchestrator als Single Entry Point implementiert werden?
**Kategorie:** Architektur  
**Priorität:** MEDIUM

**Optionen:**
- A: Ja - Unified Orchestrator als zentraler Gatekeeper
- B: Nein - Beibehalten mehrerer Orchestratoren
- C: Hybrid - Unified als Fassade, interne Orchestratoren behalten

**Verfügbare Agenten:**
- Architect Alice (Primary) - Architecture Expertise
- Integration Ivy (Secondary) - Integration Expertise
- DevOps Dana (Secondary) - DevOps Expertise
- Master Sommelier (Strategic) - Strategic Planning

**Empfehlung:** Option C (Hybrid)

---

#### Frage 8: Wie integrieren wir Sandbox und Backup System?
**Kategorie:** Architektur  
**Priorität:** MEDIUM

**Optionen:**
- A: Sandbox als obligatorischer Pre-Production Step
- B: Sandbox als optional für Experimente
- C: Hybrid - Sandbox für kritische Änderungen, direkte Deployment für low-risk

**Verfügbare Agenten:**
- DevOps Dana (Primary) - DevOps Expertise
- Security Sam (Secondary) - Security Expertise
- Architect Alice (Secondary) - Architecture Expertise
- ValidationGateAgent (Strategic) - Deployment Validation

**Empfehlung:** Option A (Obligatorisch)

---

## 🛡️ Validierung

### Trust Score
Der TruthValidatorAgent validiert alle Agenten-Empfehlungen und generiert einen Trust Score (0.0-1.0):

- **0.8+ HIGH TRUST** - Empfehlungen sind zuverlässig, User kann sicher entscheiden
- **0.6-0.8 MEDIUM TRUST** - Empfehlungen sind plausibel, aber Überprüfung empfohlen
- **<0.6 LOW TRUST** - Empfehlungen sind fragwürdig, zusätzliche Validierung erforderlich

### Validation Levels
- **VERIFIED** - Claim ist verifiziert
- **PLAUSIBLE** - Claim ist plausibel
- **QUESTIONABLE** - Claim ist fragwürdig
- **FALSE** - Claim ist falsch
- **UNVERIFIABLE** - Claim kann nicht verifiziert werden

### Confidence Levels
- **HIGH** - Hohe Konfidenz
- **MEDIUM** - Mittlere Konfidenz
- **LOW** - Niedrige Konfidenz
- **VERY_LOW** - Sehr niedrige Konfidenz

## 🔄 Workflow

1. **CLI starten** - `python3 consult_cli.py`
2. **Fragen anzeigen** - `list`
3. **Agenten konsultieren** - `consult <id>`
4. **Validierte Empfehlungen erhalten** - Trust Score und Analysis
5. **Entscheidung treffen** - Basierend auf validierten Empfehlungen
6. **History anzeigen** - `summary`

## 👥 Verfügbare Agenten

### Expert Agent Team
- **Architect Alice** - System Architecture, Big-Picture Thinking
- **UX Bob** - User Experience, Empathy, Creative Problem Solving
- **Perf Pete** - Performance Optimization, Data-Driven Analysis
- **Security Sam** - Security, Risk Assessment, Compliance
- **Integration Ivy** - System Integration, Bridge-Building
- **AI Alex** - AI/ML, Innovation, Experimental
- **DevOps Dana** - DevOps, Automation, Process-Oriented
- **Data Dana** - Data Analytics, Pattern Recognition

### Strategische Agenten
- **Master Sommelier** - Strategic Planning, Military Grade Standards
- **Knowledge Sommelier** - Project Discovery, Historical Knowledge
- **Autonomous Supervisor** - Task Scheduling, Resource Management

## 📁 Dateien

- `consult_cli.py` - CLI Interface
- `src/ai/consult_workflow.py` - Consult Workflow Logic
- `src/ai/decision_validator.py` - Decision Validator mit TruthValidatorAgent
- `src/ai/truth_validator_agent.py` - Truth Validator Agent
- `src/ai/expert_agents.py` - Expert Agent Team
- `src/ai/master_sommelier_orchestrator.py` - Master Sommelier Orchestrator

## 🧪 Testen

### Test Script
```bash
python3 test_consult_workflow.py
```

### Erwarteter Trust Score
- **Target:** >0.8 (HIGH TRUST)
- **Current:** 0.93/1.0 ✅

## 📝 Dokumentation

### Konsistenz-Analyse
- `CONSISTENCY_ANALYSIS.md` - Analyse der Widersprüche zwischen System Vision und MoE Consultation

### Agent Mapping
- `AGENT_CONSULTATION_MAPPING.md` - Mapping der Agenten zu Entscheidungsfragen

### Validator Mapping
- `VALIDATOR_MAPPING.md` - Mapping der Validator zu Entscheidungsfragen

## 🎯 Nächste Schritte

1. **CLI starten** und Fragen konsultieren
2. **Entscheidungen treffen** basierend auf validierten Empfehlungen
3. **Implementierung** basierend auf Entscheidungen
4. **Dokumentation** aktualisieren mit getroffenen Entscheidungen

## 💡 Tipps

- Starte mit **Priorität 1** Fragen (Zeitplan & Scope)
- Konsultiere **alle verfügbaren Agenten** für umfassende Perspektiven
- Prüfe den **Trust Score** vor Entscheidungen
- Nutze **spezifische Agenten** für fokussierte Analysen
- Speichere **Konsultations-History** für Nachverfolgung

## 🚨 Wichtige Hinweise

- Der Trust Score basiert auf der Qualität der Agenten-Antworten
- Detaillierte Reasonings verbessern den Trust Score
- Banking-spezifische Anforderungen werden berücksichtigt
- Military Grade Standards werden angewendet
- Security-First und Privacy-First Principles werden enforced

---

**Letzte Aktualisierung:** 2026-07-04  
**Trust Score:** 0.93/1.0 ✅  
**Status:** Produktiv bereit
