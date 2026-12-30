
# AI Dashboard Navigation Guide

## 🎯 DEINE PRODUCTION DASHBOARDS

### 1. Master Somalier Dashboard (EMPFOHLEN)
**Beschreibung:** Multi-Layer Agentic Framework mit Swarm Intelligence
**Start:** `streamlit run pages/master_somalier_dashboard.py`
**Port:** http://localhost:8501
**Features:**
- 🤖 AI Swarm Koordination
- 👥 Multi-Agent Management
- 🎛️ Rollenbasierte Steuerung
- 📊 System Status Monitoring
- 💬 Natürliche Sprachinteraktion

### 2. Banking Agents Dashboard
**Beschreibung:** Security-First Banking System
**Start:** `streamlit run pages/ai_agents.py`
**Port:** http://localhost:8501
**Features:**
- 🛡️ Banking Security Agent
- 💬 Customer Service Agent
- ⚙️ Operations Agent
- 🏦 Banking-spezifische Tools
- 📊 Compliance Reporting

### 3. Harvester Dashboard
**Beschreibung:** Daten-Sammlung und Wissensbasis
**Start:** `streamlit run pages/harvester_dashboard.py`
**Port:** http://localhost:8501
**Features:**
- 🌐 Web Scraping
- 🧠 KI Lernsystem
- 📚 Wissensbasis Management
- 🔍 Framework Analyse

### 4. Swarm Dashboard (Advanced)
**Beschreibung:** Erweiterte Agenten-Koordination
**Start:** `streamlit run src/dashboard/swarm_dashboard.py`
**Port:** http://localhost:8502
**Features:**
- 🔄 Task Management
- 📈 Performance Monitoring
- 🎯 Agenten-Koordination
- 🚀 Skalierbare Architektur

## 🚀 SOFORT STARTEN

### Option 1: Master Somalier (Production)
```bash
# Environment aktivieren
source .venv/bin/activate

# Dashboard starten
streamlit run pages/master_somalier_dashboard.py

# Browser öffnen
# http://localhost:8501
```

### Option 2: Banking Agents (Security)
```bash
source .venv/bin/activate
streamlit run pages/ai_agents.py
# http://localhost:8501
```

### Option 3: Multi-Port System
```bash
# Terminal 1: Master Dashboard
streamlit run pages/master_somalier_dashboard.py --server.port 8501

# Terminal 2: Banking Dashboard
streamlit run pages/ai_agents.py --server.port 8502
```

## 🔧 PROBLEM LÖSUNG

### Problem: "http://192.168.2.117:8502 geht nicht"
**Ursachen:**
- Dashboard nicht gestartet
- Falscher Port
- Firewall blockiert
- Network Konfiguration

**Lösungen:**
1. **Lokal testen:** http://localhost:8501 oder :8502
2. **Port prüfen:** `lsof -i :8501` und `lsof -i :8502`
3. **Firewall:** macOS Firewall und Router Settings prüfen
4. **Network:** IP-Adresse und Port-Verfügbarkeit prüfen

### Problem: "Design hat sich verändert"
**Analyse:**
- Master Somalier: KI-Swarm Interface (fortgeschritten)
- Banking Agents: Security-Fokus (stabil)
- Harvester: Daten-Sammlung (spezialisiert)

**Empfehlung:**
- **Production:** Master Somalier (vollständige Features)
- **Banking:** Banking Agents (sicher & stabil)
- **Development:** Harvester (Daten & Analyse)

## 🎯 PRODUCTION NAVIGATION

### Haupt-System (Production)
🌐 **http://localhost:8501** - Master Somalier Dashboard
- Vollständige KI-Swarm Steuerung
- Multi-Agenten-Koordination
- Rollenbasierte Zugriffe
- Produktionsreif

### Spezial-Systeme
🏦 **http://localhost:8502** - Banking Agents Dashboard
- Security-First Banking
- Banking-spezifische Agenten
- Compliance & Datenschutz

📊 **http://localhost:8503** - Harvester Dashboard
- Daten-Sammlung
- Framework Analyse
- Wissensbasis Management

## 📱 MOBILE ACCESS

**Vom gleichen Gerät:**
- http://localhost:8501 (Master)
- http://localhost:8502 (Banking)
- http://localhost:8503 (Harvester)

**Vom anderen Gerät (Netzwerk):**
- http://192.168.2.117:8501 (Master)
- http://192.168.2.117:8502 (Banking)
- http://192.168.2.117:8503 (Harvester)

## 🔍 STATUS CHECK COMMANDS

```bash
# Prozesse prüfen
ps aux | grep streamlit

# Ports prüfen
lsof -i :8501
lsof -i :8502
lsof -i :8503

# Network prüfen
netstat -an | grep 850
```
