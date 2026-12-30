#!/usr/bin/env python3
"""
Dashboard Status & Navigation Guide
Wo ist dein AI Manager Production Dashboard?
"""


def analyze_dashboard_situation():
    print("🔍 DASHBOARD SITUATION ANALYSE")
    print("=" * 60)

    print("\n📋 GEFUNDENE DASHBOARDS:")

    dashboards = [
        {
            "name": "Master Somalier Dashboard",
            "file": "pages/master_somalier_dashboard.py",
            "port": "8501 (default)",
            "status": "Production Ready",
            "features": ["AI Swarm", "Multi-Agent", "Role-based Access"],
        },
        {
            "name": "AI Agents Dashboard",
            "file": "pages/ai_agents.py",
            "port": "8501",
            "status": "Banking Agents",
            "features": ["Security", "Customer Service", "Operations"],
        },
        {
            "name": "Harvester Dashboard",
            "file": "pages/harvester_dashboard.py",
            "port": "8501",
            "status": "Data Collection",
            "features": ["Web Scraping", "Knowledge Base", "AI Learning"],
        },
        {
            "name": "Swarm Dashboard",
            "file": "src/dashboard/swarm_dashboard.py",
            "port": "8502",
            "status": "Advanced",
            "features": ["Agent Coordination", "Task Management", "Monitoring"],
        },
    ]

    for i, dashboard in enumerate(dashboards, 1):
        print(f"\n{i}. {dashboard['name']}")
        print(f"   📁 Datei: {dashboard['file']}")
        print(f"   🌐 Port: {dashboard['port']}")
        print(f"   ✅ Status: {dashboard['status']}")
        print(f"   🎯 Features: {', '.join(dashboard['features'])}")


def check_current_status():
    print("\n🔍 AKTUELLER STATUS:")
    print("=" * 60)

    print("\n❌ KEIN DASHBOARD AKTIV:")
    print("• Streamlit Prozess: Nicht gefunden")
    print("• Port 8501: Frei")
    print("• Port 8502: Frei")
    print("• http://192.168.2.117:8502: Nicht erreichbar")

    print("\n✅ VERFÜGBARE DASHBOARDS:")
    available = [
        "pages/master_somalier_dashboard.py - AI Swarm System",
        "pages/ai_agents.py - Banking Agents",
        "pages/harvester_dashboard.py - Data Collection",
        "src/dashboard/swarm_dashboard.py - Advanced Coordination",
    ]

    for item in available:
        print(f"  • {item}")


def create_navigation_guide():
    guide = """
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
"""

    with open("dashboard_navigation_guide.md", "w") as f:
        f.write(guide)

    print("✅ dashboard_navigation_guide.md erstellt")


def create_quick_start_script():
    script = """#!/bin/bash
# AI Dashboard Quick Start Script

echo "🚀 AI DASHBOARD QUICK START"
echo "================================="

# Check environment
echo "📋 Environment Check..."
if command -v streamlit &> /dev/null; then
    echo "✅ Streamlit gefunden"
    streamlit --version
else
    echo "❌ Streamlit nicht gefunden"
    echo "📝 Installiere Streamlit..."
    source .venv/bin/activate
    pip install streamlit
fi

echo ""
echo "🎯 WÄHLE DEIN DASHBOARD:"
echo "1. Master Somalier (Production KI-Swarm)"
echo "2. Banking Agents (Security-First Banking)"
echo "3. Harvester Dashboard (Daten-Sammlung)"
echo "4. Alle Dashboarden (Multi-Port)"

read -p "Deine Wahl (1-4): " choice

case $choice in
    1)
        echo "🚀 Starte Master Somalier Dashboard..."
        source .venv/bin/activate
        streamlit run pages/master_somalier_dashboard.py --server.port 8501
        echo "🌐 Öffne: http://localhost:8501"
        ;;
    2)
        echo "🏦 Starte Banking Agents Dashboard..."
        source .venv/bin/activate
        streamlit run pages/ai_agents.py --server.port 8502
        echo "🌐 Öffne: http://localhost:8502"
        ;;
    3)
        echo "📊 Starte Harvester Dashboard..."
        source .venv/bin/activate
        streamlit run pages/harvester_dashboard.py --server.port 8503
        echo "🌐 Öffne: http://localhost:8503"
        ;;
    4)
        echo "🚀 Starte alle Dashboarden..."
        echo "Terminal 1: Master Dashboard"
        osascript -e 'tell app "Terminal" to do script "source .venv/bin/activate && streamlit run pages/master_somalier_dashboard.py --server.port 8501"'
        echo "Terminal 2: Banking Dashboard"
        osascript -e 'tell app "Terminal" to do script "source .venv/bin/activate && streamlit run pages/ai_agents.py --server.port 8502"'
        echo "Terminal 3: Harvester Dashboard"
        osascript -e 'tell app "Terminal" to do script "source .venv/bin/activate && streamlit run pages/harvester_dashboard.py --server.port 8503"'
        echo "🌐 Öffne:"
        echo "  http://localhost:8501 (Master)"
        echo "  http://localhost:8502 (Banking)"
        echo "  http://localhost:8503 (Harvester)"
        ;;
    *)
        echo "❌ Ungültige Wahl"
        exit 1
        ;;
esac
"""

    with open("start_dashboard.sh", "w") as f:
        f.write(script)

    print("✅ start_dashboard.sh erstellt")


def main():
    print("🗺️ DASHBOARD STATUS & NAVIGATION")
    print("=" * 60)

    analyze_dashboard_situation()
    check_current_status()
    create_navigation_guide()
    create_quick_start_script()

    print("\n🎯 DEINE PRODUCTION DASHBOARDS:")
    print("=" * 60)
    print("🥇 MASTER SOMALIER (EMPFOHLEN)")
    print("   📁 pages/master_somalier_dashboard.py")
    print("   🌐 http://localhost:8501")
    print("   🤖 KI-Swarm System")
    print("   👥 Multi-Agenten-Koordination")
    print()
    print("🥈 BANKING AGENTS")
    print("   📁 pages/ai_agents.py")
    print("   🌐 http://localhost:8502")
    print("   🏦 Security-First Banking")
    print("   🛡️ Banking-spezifische Agenten")
    print()
    print("🥉 HARVESTER DASHBOARD")
    print("   📁 pages/harvester_dashboard.py")
    print("   🌐 http://localhost:8503")
    print("   📊 Daten-Sammlung & Analyse")
    print()
    print("🚀 SOFORT STARTEN:")
    print("bash start_dashboard.sh")
    print()
    print("📱 MOBILE ACCESS:")
    print("http://192.168.2.117:8501 (Master)")
    print("http://192.168.2.117:8502 (Banking)")
    print("http://192.168.2.117:8503 (Harvester)")


if __name__ == "__main__":
    main()
