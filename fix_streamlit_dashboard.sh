#!/bin/bash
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
