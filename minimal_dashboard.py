#!/usr/bin/env python3
"""
🍷 Minimal Master Sommelier Dashboard
Clean, working dashboard without complex dependencies
"""

import streamlit as st
import sys
import json
from datetime import datetime
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

def main():
    """Minimal working dashboard"""
    st.set_page_config(
        page_title="🍷 Master Sommelier Dashboard",
        page_icon="🍷",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
    <style>
        .main-header {
            font-size: 2.5rem;
            text-align: center;
            margin-bottom: 2rem;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: bold;
        }
        .metric-card {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 1.5rem;
            border-radius: 15px;
            border-left: 5px solid #667eea;
            margin: 1rem 0;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .status-success { color: #28a745; font-weight: bold; }
        .status-warning { color: #ffc107; font-weight: bold; }
        .status-info { color: #17a2b8; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown('<h1 class="main-header">🍷 Master Sommelier Dashboard</h1>', unsafe_allow_html=True)
    
    # Sidebar Navigation
    st.sidebar.title("🧭 Navigation")
    page = st.sidebar.selectbox("Choose Section", [
        "🏠 Overview",
        "🍷 Master Sommelier",
        "💬 Chat Interface",
        "📊 Knowledge Base",
        "⚙️ Settings"
    ])
    
    if page == "🏠 Overview":
        show_overview()
    elif page == "🍷 Master Sommelier":
        show_master_sommelier()
    elif page == "💬 Chat Interface":
        show_chat_interface()
    elif page == "📊 Knowledge Base":
        show_knowledge_base()
    elif page == "⚙️ Settings":
        show_settings()

def show_overview():
    """Show system overview"""
    st.header("🏠 System Overview")
    
    # Status Cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h4>🧠 Knowledge Base</h4>
            <p style="font-size: 2rem; font-weight: bold; margin: 0;">247</p>
            <p class="status-success">● Active</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h4>🍷 Master Sommelier</h4>
            <p style="font-size: 2rem; font-weight: bold; margin: 0;">Ready</p>
            <p class="status-success">● Proactive</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h4>💬 Chat Sessions</h4>
            <p style="font-size: 2rem; font-weight: bold; margin: 0;">42</p>
            <p class="status-info">● Today</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="metric-card">
            <h4>🔍 Insights Generated</h4>
            <p style="font-size: 2rem; font-weight: bold; margin: 0;">18</p>
            <p class="status-warning">● This Week</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Project Context
    st.markdown("---")
    st.markdown("### 🧠 Project Context")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h4>📁 Project Size</h4>
            <p><strong>Size:</strong> Medium</p>
            <p><strong>Python Files:</strong> 84</p>
            <p><strong>Last Updated:</strong> Today</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h4>🛠️ Tech Stack</h4>
            <p>• Python</p>
            <p>• Streamlit</p>
            <p>• SQLite</p>
            <p>• AI Agents</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h4>📈 Activity</h4>
            <p><strong>Code Reviews:</strong> 12</p>
            <p><strong>Security Checks:</strong> 8</p>
            <p><strong>Optimizations:</strong> 5</p>
        </div>
        """, unsafe_allow_html=True)

def show_master_sommelier():
    """Show Master Sommelier interface"""
    st.header("🍷 Master Sommelier - Your Proactive AI Partner")
    
    # Generate Insights
    col1, col2 = st.columns([3, 1])
    
    with col2:
        if st.button("🔄 Generate Insights", help="Analyze project and generate insights"):
            with st.spinner("🧠 Analyzing your project..."):
                st.session_state.insights = [
                    {
                        "type": "optimization",
                        "title": "Database Query Optimization",
                        "description": "Several database queries could be optimized with proper indexing",
                        "confidence": 0.85,
                        "priority": "medium",
                        "action_items": ["Add indexes to frequently queried columns", "Implement query caching", "Use connection pooling"]
                    },
                    {
                        "type": "security",
                        "title": "Security Hardening Needed",
                        "description": "Authentication system could benefit from additional security measures",
                        "confidence": 0.92,
                        "priority": "high",
                        "action_items": ["Implement rate limiting", "Add 2FA support", "Review secret management"]
                    },
                    {
                        "type": "code_quality",
                        "title": "Test Coverage Improvement",
                        "description": "Critical components lack comprehensive test coverage",
                        "confidence": 0.78,
                        "priority": "medium",
                        "action_items": ["Add unit tests for core functions", "Implement integration tests", "Set up CI/CD pipeline"]
                    }
                ]
                st.success(f"Generated {len(st.session_state.insights)} insights!")
    
    with col1:
        if st.session_state.get('insights'):
            st.markdown("### 💡 Proactive Insights")
            
            for i, insight in enumerate(st.session_state.insights):
                priority_color = {
                    'high': '#dc3545',
                    'medium': '#ffc107',
                    'low': '#28a745'
                }.get(insight['priority'], '#666')
                
                st.markdown(f"""
                <div style="padding: 1rem; margin: 0.5rem 0; border-radius: 8px; 
                           background-color: {priority_color}20; border-left: 4px solid {priority_color};">
                    <h4 style="margin: 0; color: {priority_color};">
                        {insight['type'].title()}: {insight['title']}
                    </h4>
                    <p style="margin: 0.5rem 0;">{insight['description']}</p>
                    <p><strong>Confidence:</strong> {insight['confidence']:.2f} | <strong>Priority:</strong> {insight['priority'].upper()}</p>
                </div>
                """, unsafe_allow_html=True)
                
                if insight['action_items']:
                    st.markdown("**📋 Action Items:**")
                    for item in insight['action_items']:
                        st.checkbox(item, key=f"action_{i}_{item}")
        else:
            st.info("No insights generated yet. Click 'Generate Insights' to analyze your project.")
    
    # Chat Interface
    st.markdown("---")
    st.markdown("### 💬 Chat with Master Sommelier")
    
    user_message = st.text_input("Ask anything about your project:", 
                                 placeholder="e.g., 'How can I improve my code quality?'")
    
    if st.button("🍷 Ask Master Sommelier"):
        if user_message:
            st.success("🧠 Processing your question...")
            
            # Simulate response
            responses = {
                "quality": "I've analyzed your codebase and found several opportunities for improvement. Consider adding more comprehensive tests and improving documentation.",
                "security": "Your security posture is generally good, but I recommend implementing additional authentication measures and reviewing secret management.",
                "optimization": "I've identified several optimization opportunities, particularly in database queries and caching strategies.",
                "default": f"That's an interesting question about '{user_message}'. Let me analyze your project and provide specific recommendations."
            }
            
            # Determine response category
            if any(word in user_message.lower() for word in ['quality', 'code', 'improve']):
                response = responses["quality"]
            elif any(word in user_message.lower() for word in ['security', 'auth', 'vulnerability']):
                response = responses["security"]
            elif any(word in user_message.lower() for word in ['optimize', 'performance', 'speed']):
                response = responses["optimization"]
            else:
                response = responses["default"]
            
            st.markdown("### 🤖 Master Sommelier Response")
            st.write(response)
            
            st.markdown("**💭 Suggested Follow-ups:**")
            suggestions = [
                "Show me specific code examples",
                "What are the priority items?",
                "How should I implement this?",
                "Are there any risks?"
            ]
            
            cols = st.columns(4)
            for i, suggestion in enumerate(suggestions):
                with cols[i]:
                    if st.button(suggestion, key=f"suggestion_{i}"):
                        st.session_state.followup = suggestion
        else:
            st.warning("Please enter a message.")

def show_chat_interface():
    """Show chat interface"""
    st.header("💬 Chat Interface")
    
    st.markdown("""
    **NoteGPT-Style Chat Interface**
    
    Clean, modern chat with context awareness and proactive suggestions.
    """)
    
    # Chat messages
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    # Display messages
    for message in st.session_state.messages:
        is_user = message['role'] == 'user'
        
        st.markdown(f"""
        <div style="display: flex; {'justify-content: flex-end;' if is_user else 'justify-content: flex-start;'} margin: 1rem 0;">
            <div style="max-width: 70%; padding: 1rem; border-radius: 12px; 
                       background-color: {'#8B5CF6' if is_user else '#F3F4F6'}; 
                       color: {'white' if is_user else 'black'};">
                <div style="font-weight: 600; margin-bottom: 0.5rem;">
                    {'You' if is_user else '🍷 Master Sommelier'}
                </div>
                <div>{message['content']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Input
    user_input = st.text_input("Type your message:", key="chat_input")
    
    if st.button("Send") and user_input:
        # Add user message
        st.session_state.messages.append({
            'role': 'user',
            'content': user_input,
            'timestamp': datetime.now().strftime('%H:%M')
        })
        
        # Simulate AI response
        ai_response = f"I understand you're asking about '{user_input}'. Based on your project analysis, I recommend focusing on code quality and security improvements."
        
        st.session_state.messages.append({
            'role': 'assistant',
            'content': ai_response,
            'timestamp': datetime.now().strftime('%H:%M')
        })
        
        st.rerun()

def show_knowledge_base():
    """Show knowledge base interface"""
    st.header("📊 Knowledge Base")
    
    st.markdown("""
    **Unified Knowledge Management**
    
    Centralized storage with automatic migration from scattered JSON files.
    """)
    
    # Stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Entries", "247")
    with col2:
        st.metric("Categories", "5")
    with col3:
        st.metric("Avg Confidence", "0.82")
    with col4:
        st.metric("Recent (7d)", "18")
    
    # Search
    st.markdown("---")
    st.markdown("### 🔍 Search Knowledge Base")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_query = st.text_input("Search accumulated knowledge:")
    
    with col2:
        category = st.selectbox("Category:", ["All", "sommelier", "security", "ui", "code"])
    
    if search_query and st.button("🔍 Search"):
        with st.spinner("Searching..."):
            # Simulate search results
            st.success(f"Found 3 results for '{search_query}':")
            
            results = [
                {"category": "sommelier", "confidence": 0.9, "content": "UI analysis patterns for dashboard components"},
                {"category": "security", "confidence": 0.85, "content": "Authentication best practices for Streamlit apps"},
                {"category": "code", "confidence": 0.78, "content": "Python optimization techniques for better performance"}
            ]
            
            for i, result in enumerate(results):
                with st.expander(f"{result['category'].title()}: {result['content'][:50]}...", expanded=i == 0):
                    st.markdown(f"**Confidence:** {result['confidence']:.2f}")
                    st.markdown(f"**Category:** {result['category']}")
                    st.markdown(f"**Content:** {result['content']}")

def show_settings():
    """Show settings page"""
    st.header("⚙️ Settings")
    
    st.markdown("""
    **System Configuration**
    
    Customize your Master Sommelier experience.
    """)
    
    # Knowledge Base Settings
    st.markdown("### 🗂️ Knowledge Base Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.checkbox("Auto-migrate from JSON files", value=True)
        st.checkbox("Enable learning from interactions", value=True)
        st.checkbox("Backup knowledge base", value=False)
    
    with col2:
        st.selectbox("Retention period", ["30 days", "90 days", "1 year", "Forever"])
        st.selectbox("Confidence threshold", ["0.5", "0.7", "0.8", "0.9"])
        st.checkbox("Enable analytics", value=True)
    
    # AI Settings
    st.markdown("### 🤖 AI Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.selectbox("AI Model", ["Master Sommelier", "GPT-4", "Claude", "Local LLM"])
        st.slider("Creativity", 0.0, 1.0, 0.7)
        st.slider("Response Length", 50, 500, 200)
    
    with col2:
        st.checkbox("Enable proactive suggestions", value=True)
        st.checkbox("Show confidence scores", value=True)
        st.checkbox("Enable context awareness", value=True)
    
    # Save button
    if st.button("💾 Save Settings"):
        st.success("Settings saved successfully!")

if __name__ == "__main__":
    main()
