#!/usr/bin/env python3
"""
🍷 Simple Master Sommelier Launcher
Clean, working interface without complex dependencies
"""

import streamlit as st
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

def main():
    """Simple launcher for Master Sommelier"""
    st.set_page_config(
        page_title="🍷 Master Sommelier",
        page_icon="🍷",
        layout="centered"
    )
    
    # Header
    st.markdown("""
    # 🍷 Master Sommelier
    
    **Your Proactive AI Partner**
    
    Local-first AI assistant with unified knowledge base
    """)
    
    # Status
    st.markdown("## 📊 System Status")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; border: 2px solid #10B981; border-radius: 10px; background: #f0fdf4;">
            <h3>✅ Ready</h3>
            <p>Knowledge Base</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; border: 2px solid #8B5CF6; border-radius: 10px; background: #faf5ff;">
            <h3>🍷 Active</h3>
            <p>Master Sommelier</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; border: 2px solid #F59E0B; border-radius: 10px; background: #fffbeb;">
            <h3>💬 Available</h3>
            <p>Chat Interface</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Launch Options
    st.markdown("## 🚀 Launch Options")
    
    # Enhanced Dashboard
    st.markdown("### 🍷 Enhanced Dashboard")
    st.markdown("**Full Master Sommelier integration with proactive insights**")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if st.button("🚀 Launch Enhanced Dashboard", type="primary", use_container_width=True):
            st.success("🚀 Dashboard launching...")
            st.info("Run this command in your terminal:")
            st.code("streamlit run dashboard/main.py", language="bash")
            
            st.markdown("**Features:**")
            st.write("• 🍷 Master Sommelier proactive analysis")
            st.write("• 💡 Real-time insights generation")
            st.write("• 🔍 Knowledge base search")
            st.write("• 💬 Integrated chat interface")
            st.write("• 📊 Project context awareness")
    
    with col2:
        st.markdown("**Quick Commands:**")
        st.write("```bash")
        st.write("# Launch dashboard")
        st.write("streamlit run dashboard/main.py")
        st.write("")
        st.write("# Launch chat only")
        st.write("streamlit run src/ui/notegpt_chat.py")
        st.write("```")
    
    # Standalone Chat
    st.markdown("---")
    st.markdown("### 💬 Standalone Chat Interface")
    st.markdown("**NoteGPT-style chat with multi-model support**")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if st.button("💬 Launch Chat Interface", type="secondary", use_container_width=True):
            st.success("💬 Chat interface launching...")
            st.info("Run this command in your terminal:")
            st.code("streamlit run src/ui/notegpt_chat.py", language="bash")
            
            st.markdown("**Features:**")
            st.write("• 🤖 Multi-model AI support")
            st.write("• 📁 File upload & analysis")
            st.write("• 💡 Proactive suggestions")
            st.write("• 📚 Knowledge integration")
            st.write("• 🎯 Context-aware responses")
    
    with col2:
        st.markdown("**Test Queries:**")
        st.write("• 'Analyze my code quality'")
        st.write("• 'Check security issues'")
        st.write("• 'Suggest optimizations'")
        st.write("• 'What's my tech stack?'")
    
    # Quick Setup
    st.markdown("---")
    st.markdown("## ⚡ Quick Setup")
    
    with st.expander("🔧 First Time Setup", expanded=False):
        st.markdown("""
        ### 1. Check Dependencies
        ```bash
        pip install streamlit pandas plotly
        ```
        
        ### 2. Initialize Knowledge Base
        The system automatically migrates from:
        - `memory/sommelier_edge_harvest.json`
        - `memory/sommelier_harvest.json`
        - `data/knowledge_base.json`
        
        ### 3. Launch Interface
        Choose Dashboard or Chat interface above.
        """)
    
    # System Information
    st.markdown("---")
    st.markdown("## ℹ️ About Master Sommelier")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **🧠 Core Features:**
        - Proactive code analysis
        - Security vulnerability detection
        - Performance optimization suggestions
        - Project context awareness
        - Unified knowledge management
        """)
    
    with col2:
        st.markdown("""
        **🛠️ Technical Stack:**
        - Python 3.8+
        - Streamlit dashboard
        - SQLite knowledge base
        - Local-first architecture
        - Multi-modal AI interface
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; margin-top: 2rem;">
        <p>🍷 Master Sommelier • Proactive AI Partner • Local-First Architecture</p>
        <p>Transforming from reactive bot to proactive development assistant</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
