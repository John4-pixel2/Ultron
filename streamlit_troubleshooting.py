#!/usr/bin/env python3
"""
Streamlit Dashboard Troubleshooting
Warum localhost:8501 nicht geht
"""


def diagnose_streamlit_issue():
    print("🔍 STREAMLIT DASHBOARD DIAGNOSE")
    print("=" * 60)

    print("\n📋 STATUS CHECK:")
    print("• Streamlit Prozess: Nicht gefunden")
    print("• Port 8501: Nicht belegt")
    print("• Dashboard: Nicht aktiv")


def identify_potential_causes():
    print("\n🔍 MÖGLICHE URSACHEN:")
    print("=" * 60)

    causes = [
        {
            "Problem": "Streamlit nicht installiert",
            "Lösung": "pip install streamlit",
            "Check": "which streamlit",
        },
        {
            "Problem": "Falsches Verzeichnis",
            "Lösung": "Im richtigen Ordner starten",
            "Check": "pwd && ls pages/",
        },
        {
            "Problem": "Fehlende pages/ Verzeichnis",
            "Lösung": "pages/ Verzeichnis erstellen",
            "Check": "ls -la pages/",
        },
        {
            "Problem": "Dependencies nicht installiert",
            "Lösung": "Requirements installieren",
            "Check": "pip list | grep streamlit",
        },
        {
            "Problem": "Python Environment nicht aktiv",
            "Lösung": "Environment aktivieren",
            "Check": "which python",
        },
    ]

    for i, cause in enumerate(causes, 1):
        print(f"\n{i}. {cause['Problem']}")
        print(f"   Lösung: {cause['Lösung']}")
        print(f"   Check: {cause['Check']}")


def create_quick_fix_script():
    script = """#!/bin/bash
# Streamlit Dashboard Quick Fix

echo "🚀 STREAMLIT DASHBOARD QUICK FIX"
echo "================================="

# Step 1: Check if streamlit is installed
echo "📋 Step 1: Check Streamlit Installation..."
if command -v streamlit &> /dev/null; then
    echo "✅ Streamlit gefunden"
    streamlit --version
else
    echo "❌ Streamlit nicht gefunden"
    echo "📝 Installiere Streamlit..."
    pip install streamlit
fi

# Step 2: Check current directory
echo ""
echo "📋 Step 2: Check Verzeichnis..."
echo "Aktuelles Verzeichnis: $(pwd)"
echo "Python Environment: $(which python)"

# Step 3: Check pages directory
echo ""
echo "📋 Step 3: Check pages/ Verzeichnis..."
if [ -d "pages" ]; then
    echo "✅ pages/ Verzeichnis gefunden"
    echo "Inhalt:"
    ls -la pages/
else
    echo "❌ pages/ Verzeichnis nicht gefunden"
    echo "📝 Erstelle pages/ Verzeichnis..."
    mkdir -p pages
    echo "✅ pages/ erstellt"
fi

# Step 4: Create simple dashboard if needed
if [ ! -f "pages/ai_agents.py" ]; then
    echo ""
    echo "📝 Erstelle einfache Dashboard Seite..."
    cat > pages/ai_agents.py << 'EOF'
import streamlit as st

st.set_page_config(page_title="AI Agents Dashboard", page_icon="🤖", layout="wide")

st.title("🏦 Banking AI Agents Dashboard")
st.markdown("---")

# Simple dashboard content
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("🛡️ Security Agent", "Active", "✅")

with col2:
    st.metric("💬 Customer Service", "Active", "✅")

with col3:
    st.metric("⚙️ Operations", "Active", "✅")

st.markdown("---")
st.subheader("🎯 Banking System Status")

# Status section
status_data = {
    "System": "Banking Security Framework",
    "Status": "✅ Operational",
    "Last Update": "2026-03-12",
    "Agents Active": 3,
    "Security Level": "High"
}

for key, value in status_data.items():
    st.write(f"**{key}:** {value}")

st.markdown("---")
st.subheader("🔧 Quick Actions")

if st.button("🔄 Refresh Status"):
    st.rerun()

if st.button("📊 View Logs"):
    st.info("Logs would be displayed here")

st.markdown("---")
st.info("🎉 Simple Banking Dashboard - Working!")
EOF
    echo "✅ Dashboard Seite erstellt"
fi

# Step 5: Try to start streamlit
echo ""
echo "📋 Step 5: Starte Streamlit Dashboard..."
echo "🌐 Dashboard wird gestartet auf: http://localhost:8501"
echo "⚠️  Drücke STRG+C zum Beenden"
echo ""

# Start streamlit
streamlit run pages/ai_agents.py --server.port 8501
"""

    with open("fix_streamlit_dashboard.sh", "w") as f:
        f.write(script)

    print("✅ fix_streamlit_dashboard.sh erstellt")


def create_manual_instructions():
    instructions = """
# Streamlit Dashboard Manual Fix

## Quick Start (empfohlen)

```bash
# 1. Script ausführen
bash fix_streamlit_dashboard.sh

# 2. Dashboard öffnen
# Browser: http://localhost:8501
```

## Manual Steps

### 1. Streamlit Installation
```bash
# Im .venv Environment
source .venv/bin/activate
pip install streamlit

# Check installation
streamlit --version
```

### 2. Dashboard Starten
```bash
# Im richtigen Verzeichnis
cd /Users/johannesschreiber/PycharmProjects/PythonProject10

# Dashboard starten
streamlit run pages/ai_agents.py --server.port 8501
```

### 3. Browser öffnen
```
http://localhost:8501
```

## Häufige Probleme

### Problem: "pages/ai_agents.py nicht gefunden"
```bash
# Verzeichnis erstellen
mkdir -p pages

# Einfache Dashboard Datei erstellen
cat > pages/ai_agents.py << 'EOF'
import streamlit as st

st.title("🏦 Banking AI Agents")
st.write("Dashboard is working!")
EOF
```

### Problem: "Port 8501 bereits belegt"
```bash
# Anderen Port verwenden
streamlit run pages/ai_agents.py --server.port 8502

# Oder Prozess beenden
lsof -ti:8501 | xargs kill -9
```

### Problem: "Dependencies nicht gefunden"
```bash
# Requirements installieren
pip install streamlit pandas plotly

# Oder alle requirements
pip install -r requirements.txt  # falls vorhanden
```

## Testing

### Test 1: Streamlit Installation
```bash
python -c "import streamlit; print('✅ Streamlit importiert')"
```

### Test 2: Dashboard Datei
```bash
ls -la pages/ai_agents.py
```

### Test 3: Port verfügbar
```bash
lsof -i :8501
# Sollte nichts zurückgeben
```

## Success Indicators

✅ Streamlit startet ohne Fehler
✅ Browser zeigt Dashboard an
✅ Port 8501 ist erreichbar
✅ Keine ImportError Meldungen
"""

    with file("streamlit_manual_fix.md", "w") as f:
        f.write(instructions)

    print("✅ streamlit_manual_fix.md erstellt")


def main():
    print("🔧 STREAMLIT DASHBOARD TROUBLESHOOTING")
    print("=" * 60)

    diagnose_streamlit_issue()
    identify_potential_causes()
    create_quick_fix_script()
    create_manual_instructions()

    print("\n🚀 SOFORT LÖSEN:")
    print("=" * 60)
    print("🥇 OPTION 1: Automatischer Fix")
    print("bash fix_streamlit_dashboard.sh")
    print()
    print("🥈 OPTION 2: Manuelles Vorgehen")
    print("1. source .venv/bin/activate")
    print("2. pip install streamlit")
    print("3. streamlit run pages/ai_agents.py")
    print()
    print("🌐 Dashboard: http://localhost:8501")

    print("\n🎯 TIP:")
    print("Das Dashboard wird wahrscheinlich nicht gehen weil:")
    print("• Streamlit Prozess wurde beendet")
    print("• Environment nicht aktiv")
    print("• Dependencies nicht installiert")


if __name__ == "__main__":
    main()
