import streamlit as st
import asyncio
from datetime import datetime
from pathlib import Path
import sys

# Add project root to sys.path for module discovery (e.g., 'src')
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

class ModernMasterSommelierDashboard:
    """Modern Master Sommelier Dashboard (Simplified Mock Version)"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        # In this simplified version, we always run with mock data
        
    def get_system_status(self):
        """Get comprehensive system status (Mock Data)"""
        return {
            'system_health': {
                'status': 'operational (mock)',
                'active_agents': 3,
                'success_rate': 90.0,
                'last_update': datetime.now().isoformat()
            },
            'capabilities': {
                'total_capabilities': 8,
                'core_systems': ['Mock IPC Bridge', 'Mock Psychology Testing'],
                'agent_types': ['Mock Development', 'Mock Security']
            },
            'deployment_status': {
                'production_ready': False,
                'last_deployment': 'N/A',
                'environment': 'development (mock)'
            }
        }
    
    async def run_orchestration(self, intent: str):
        """Run orchestration with modern interface (Mock Data)"""
        # Simulate some asynchronous work
        await asyncio.sleep(1) 
        
        return {
            'status': 'success',
            'result': 'Mock orchestration completed for intent',
            'details': {
                'status': 'MOCK_APPROVED',
                'confidence': '75.0%',
                'risk_level': 'MOCK_LOW',
                'components_found': '1234 (mock)'
            }
        }

# Streamlit UI
st.set_page_config(
    page_title="Modern Master Sommelier Dashboard",
    page_icon="🍷",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for a futuristic vibe
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
        color: #e0e0e0;
    }
    .stButton>button {
        background-color: #6a0dad;
        color: white;
        border-radius: 5px;
        border: none;
        padding: 10px 20px;
        font-size: 16px;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #8a2be2;
        transform: scale(1.05);
    }
    .stTextInput>div>div>input {
        background-color: #1e1e2e;
        color: #e0e0e0;
        border: 1px solid #6a0dad;
        border-radius: 5px;
    }
    .stTextArea>div>div>textarea {
        background-color: #1e1e2e;
        color: #e0e0e0;
        border: 1px solid #6a0dad;
        border-radius: 5px;
    }
    .stAlert {
        background-color: #2a2a4a;
        color: #e0e0e0;
        border-left: 5px solid #6a0dad;
    }
    h1, h2, h3, h4, h5, h6 {
        color: #9370db;
    }
    .reportview-container .main .block-container {
        padding-top: 2rem;
        padding-right: 2rem;
        padding-left: 2rem;
        padding-bottom: 2rem;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🍷 Modern Master Sommelier Dashboard")
st.markdown("### _Strategisches KI-Betriebssystem_")

dashboard = ModernMasterSommelierDashboard(project_root)

# --- System Status Section ---
st.header("📊 System Status (Mock Data)")
system_status = dashboard.get_system_status()

col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="System Health", value=system_status["system_health"]["status"])
with col2:
    st.metric(label="Active Agents", value=system_status["system_health"]["active_agents"])
with col3:
    st.metric(label="Success Rate", value=f"{system_status['system_health']['success_rate']}%")

st.markdown(f"**Last Update:** {system_status['system_health']['last_update']}")
st.markdown(f"**Total Capabilities:** {system_status['capabilities']['total_capabilities']}")
st.markdown(f"**Core Systems:** {', '.join(system_status['capabilities']['core_systems'])}")
st.markdown(f"**Agent Types:** {', '.join(system_status['capabilities']['agent_types'])}")
st.markdown(f"**Production Ready:** {'✅ YES' if system_status['deployment_status']['production_ready'] else '❌ NO'}")
st.markdown(f"**Environment:** {system_status['deployment_status']['environment']}")

st.markdown("---")

# --- Orchestration Section ---
st.header("🚀 Orchestration (Mock Mode)")
st.info("This is a simplified mock version. For real orchestration, integrate with the Master Sommelier Engine.")

intent_input = st.text_input("Enter your intent for orchestration:", "Analyze market trends for Q3")

if st.button("Run Orchestration"):
    if intent_input:
        with st.spinner("Running mock orchestration..."):
            result = asyncio.run(dashboard.run_orchestration(intent_input))
            
            if result['status'] == 'success':
                st.success("Orchestration completed successfully (Mock Mode)!")
                st.json(result['details'])
            else:
                st.error(f"Error during mock orchestration: {result.get('error', 'Unknown mock error')}")
    else:
        st.warning("Please enter an intent to run orchestration.")

st.markdown("---")

st.markdown("""
    <div style="text-align: center; color: #8a2be2;">
        <p>Powered by Verdent AI 🚀🍷</p>
    </div>
    """, unsafe_allow_html=True)

st.sidebar.header("Dashboard Info")
st.sidebar.write("This dashboard provides a modern interface for the Master Sommelier Engine.")
st.sidebar.write("It is currently running in a **simplified mock data mode**.")
st.sidebar.info("To run this Streamlit app: `streamlit run pages/modern_master_sommelier_streamlit.py --server.port 8502`")
