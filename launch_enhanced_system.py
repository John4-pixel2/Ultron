#!/usr/bin/env python3
"""
🚀 Enhanced System Launcher
Launch the integrated Master Sommelier system
"""

import os
import sys
import subprocess
import streamlit as st
from pathlib import Path

def main():
    """Main launcher for enhanced system"""
    st.set_page_config(
        page_title="🍷 Enhanced AI System Launcher",
        page_icon="🍷",
        layout="centered"
    )
    
    st.markdown("""
    # 🍷 Enhanced AI System Launcher
    
    Welcome to your integrated AI system with Master Sommelier!
    """)
    
    # System Status
    st.markdown("## 📊 System Status")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; border: 2px solid #10B981; border-radius: 10px;">
            <h3>✅ Knowledge Base</h3>
            <p>Centralized & Ready</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; border: 2px solid #8B5CF6; border-radius: 10px;">
            <h3>🍷 Master Sommelier</h3>
            <p>Proactive & Enhanced</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; border: 2px solid #F59E0B; border-radius: 10px;">
            <h3>💬 Chat Interface</h3>
            <p>NoteGPT Style</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Launch Options
    st.markdown("## 🚀 Launch Options")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🍷 Enhanced Dashboard")
        st.markdown("**Master Sommelier integrated dashboard**")
        
        if st.button("🚀 Launch Enhanced Dashboard", type="primary", use_container_width=True):
            st.success("🚀 Launching Enhanced Dashboard...")
            st.code("streamlit run dashboard/main.py")
            st.info("Open your terminal and run: `streamlit run dashboard/main.py`")
        
        st.markdown("**Features:**")
        st.write("• 🍷 Master Sommelier integration")
        st.write("• 💡 Proactive insights")
        st.write("• 🔍 Knowledge base search")
        st.write("• 💬 Enhanced chat")
    
    with col2:
        st.markdown("### 💬 NoteGPT-Style Chat")
        st.markdown("**Standalone chat interface**")
        
        if st.button("💬 Launch Chat Interface", type="secondary", use_container_width=True):
            st.success("💬 Launching Chat Interface...")
            st.code("streamlit run src/ui/notegpt_chat.py")
            st.info("Open your terminal and run: `streamlit run src/ui/notegpt_chat.py`")
        
        st.markdown("**Features:**")
        st.write("• 🤖 Multi-model support")
        st.write("• 📁 File upload & analysis")
        st.write("• 💡 Proactive insights")
        st.write("• 📊 Knowledge integration")
    
    # Quick Start Guide
    st.markdown("---")
    st.markdown("## 📋 Quick Start Guide")
    
    with st.expander("🔧 First Time Setup", expanded=False):
        st.markdown("""
        ### 1. Install Dependencies
        ```bash
        pip install streamlit pandas plotly
        ```
        
        ### 2. Initialize Knowledge Base
        The system will automatically migrate existing knowledge from:
        - `memory/sommelier_edge_harvest.json`
        - `memory/sommelier_harvest.json`
        - `data/knowledge_base.json`
        
        ### 3. Launch Your Preferred Interface
        Choose either the Enhanced Dashboard or standalone Chat Interface.
        """)
    
    with st.expander("🧠 Test Master Sommelier", expanded=False):
        st.markdown("""
        ### Test Commands to try:
        
        **In the chat interface:**
        - "Analyze my project quality"
        - "Check for security issues"
        - "Suggest optimizations"
        - "What's my project tech stack?"
        
        **In the dashboard:**
        - Click "Generate Insights" for proactive analysis
        - Use the knowledge base search
        - Explore project context
        """)
    
    # System Information
    st.markdown("---")
    st.markdown("## ℹ️ System Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **🧠 Knowledge Manager:**
        - SQLite-based storage
        - Automatic migration
        - Full-text search
        - Category filtering
        """)
    
    with col2:
        st.markdown("""
        **🍷 Master Sommelier:**
        - Proactive analysis
        - Project context awareness
        - Multi-intent understanding
        - Actionable insights
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; margin-top: 2rem;">
        <p>🍷 Enhanced AI System • Master Sommelier Integration • Proactive AI Partner</p>
        <p>Transforming from reactive bot to proactive assistant</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
