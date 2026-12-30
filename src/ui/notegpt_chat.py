#!/usr/bin/env python3
"""
💬 NoteGPT-Style Chat Interface
Multi-model support with clean, modern interface
"""

import streamlit as st
import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
import sys

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.agents.master_sommelier import master_sommelier
from src.core.knowledge.centralized_manager import knowledge_manager

logger = logging.getLogger(__name__)

class NotegptChatInterface:
    """NoteGPT-style chat interface with multi-model support"""
    
    def __init__(self):
        self.models = {
            'Master Sommelier': {
                'description': 'Your proactive AI partner with deep project knowledge',
                'icon': '🍷',
                'color': '#8B5CF6'
            },
            'Code Assistant': {
                'description': 'Specialized in code analysis and optimization',
                'icon': '💻',
                'color': '#3B82F6'
            },
            'Security Expert': {
                'description': 'Security analysis and vulnerability assessment',
                'icon': '🔒',
                'color': '#EF4444'
            },
            'Knowledge Base': {
                'description': 'Search your accumulated knowledge',
                'icon': '📚',
                'color': '#10B981'
            }
        }
    
    def render_sidebar(self):
        """Render sidebar with model selection and options"""
        st.sidebar.markdown("### 🤖 AI Model Selection")
        
        # Model selection
        selected_model = st.sidebar.selectbox(
            "Choose your AI assistant:",
            list(self.models.keys()),
            index=0,
            help="Different models have different specializations"
        )
        
        # Display model info
        model_info = self.models[selected_model]
        st.sidebar.markdown(f"""
        <div style="padding: 10px; border-radius: 8px; background-color: {model_info['color']}20; border-left: 4px solid {model_info['color']};">
            <h4>{model_info['icon']} {selected_model}</h4>
            <p style="font-size: 0.9em; margin: 0;">{model_info['description']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.sidebar.markdown("---")
        
        # Knowledge base stats
        stats = knowledge_manager.get_stats()
        st.sidebar.markdown("### 📊 Knowledge Base")
        st.sidebar.metric("Total Entries", stats.get('total_entries', 0))
        st.sidebar.metric("Avg Confidence", f"{stats.get('average_confidence', 0):.2f}")
        
        # Categories
        if stats.get('by_category'):
            st.sidebar.markdown("**Categories:**")
            for category, count in stats['by_category'].items():
                st.sidebar.write(f"• {category}: {count}")
        
        st.sidebar.markdown("---")
        
        # Quick actions
        st.sidebar.markdown("### ⚡ Quick Actions")
        if st.sidebar.button("🔍 Analyze Project", help="Get proactive insights"):
            st.session_state.show_proactive = True
        
        if st.sidebar.button("📈 View Stats", help="See detailed statistics"):
            st.session_state.show_stats = True
        
        if st.sidebar.button("🧠 Search Knowledge", help="Search your knowledge base"):
            st.session_state.show_search = True
        
        return selected_model
    
    def render_chat_interface(self, selected_model: str):
        """Render main chat interface"""
        st.markdown(f"""
        <div style="text-align: center; margin-bottom: 2rem;">
            <h1>{self.models[selected_model]['icon']} AI Chat</h1>
            <p style="color: #666;">{self.models[selected_model]['description']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Chat messages container
        chat_container = st.container()
        
        with chat_container:
            # Display chat messages
            for message in st.session_state.get('messages', []):
                self._render_message(message)
            
            # Chat input
            with st.form(key="chat_form", clear_on_submit=True):
                col1, col2 = st.columns([4, 1])
                
                with col1:
                    user_input = st.text_input(
                        "Type your message...",
                        placeholder="Ask anything about your project...",
                        label_visibility="collapsed"
                    )
                
                with col2:
                    submit_button = st.form_submit_button("Send", type="primary")
                
                # File upload
                uploaded_file = st.file_uploader(
                    "Or upload a file to analyze",
                    type=['txt', 'py', 'md', 'json'],
                    help="Upload code files, documentation, or data files"
                )
                
                if submit_button and user_input:
                    self._handle_user_message(user_input, selected_model)
                elif uploaded_file:
                    self._handle_file_upload(uploaded_file, selected_model)
    
    def _render_message(self, message: Dict[str, Any]):
        """Render individual chat message"""
        is_user = message['role'] == 'user'
        
        # Message container
        st.markdown(f"""
        <div style="display: flex; {'justify-content: flex-end;' if is_user else 'justify-content: flex-start;'} margin: 1rem 0;">
            <div style="max-width: 70%; padding: 1rem; border-radius: 12px; 
                       background-color: {'#8B5CF6' if is_user else '#F3F4F6'}; 
                       color: {'white' if is_user else 'black'};
                       {'border-top-right-radius: 4px;' if is_user else 'border-top-left-radius: 4px;'}">
                <div style="font-weight: 600; margin-bottom: 0.5rem;">
                    {'You' if is_user else message.get('model', 'AI Assistant')}
                </div>
                <div>{message['content']}</div>
                <div style="font-size: 0.8em; opacity: 0.7; margin-top: 0.5rem;">
                    {message.get('timestamp', '')}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Render additional content
        if message.get('proactive_insights'):
            self._render_proactive_insights(message['proactive_insights'])
        
        if message.get('suggestions'):
            self._render_suggestions(message['suggestions'])
    
    def _render_proactive_insights(self, insights: List[Dict[str, Any]]):
        """Render proactive insights"""
        with st.expander("💡 Proactive Insights", expanded=True):
            for insight in insights[:3]:  # Show top 3
                priority_color = {
                    'high': '#EF4444',
                    'medium': '#F59E0B',
                    'low': '#10B981'
                }.get(insight.get('priority', 'low'), '#666')
                
                st.markdown(f"""
                <div style="padding: 1rem; margin: 0.5rem 0; border-radius: 8px; 
                           background-color: {priority_color}20; border-left: 4px solid {priority_color};">
                    <h4 style="margin: 0; color: {priority_color};">
                        {insight.get('title', 'Insight')}
                    </h4>
                    <p style="margin: 0.5rem 0;">{insight.get('description', '')}</p>
                    {f"<small><strong>Action Items:</strong> {', '.join(insight.get('action_items', []))}</small>" if insight.get('action_items') else ''}
                </div>
                """, unsafe_allow_html=True)
    
    def _render_suggestions(self, suggestions: List[str]):
        """Render suggestion buttons"""
        if suggestions:
            st.markdown("**💭 Suggested follow-ups:**")
            cols = st.columns(min(len(suggestions), 3))
            for i, suggestion in enumerate(suggestions[:3]):
                with cols[i]:
                    if st.button(suggestion, key=f"suggestion_{i}"):
                        self._handle_user_message(suggestion, st.session_state.get('selected_model', 'Master Sommelier'))
    
    async def _handle_user_message(self, message: str, model: str):
        """Handle user message and get response"""
        # Add user message
        user_message = {
            'role': 'user',
            'content': message,
            'timestamp': datetime.now().strftime('%H:%M'),
            'model': model
        }
        
        if 'messages' not in st.session_state:
            st.session_state.messages = []
        st.session_state.messages.append(user_message)
        
        # Get AI response
        with st.spinner("Thinking..."):
            try:
                if model == 'Master Sommelier':
                    response = await master_sommelier.chat_with_context(
                        message, 
                        {'session_id': st.session_state.get('session_id')}
                    )
                else:
                    # Fallback response for other models
                    response = {
                        'message': f"I'm the {model}. {message} - I'm processing your request.",
                        'proactive_insights': [],
                        'suggestions': [f"Tell me more about {message}"],
                        'timestamp': datetime.now().isoformat()
                    }
                
                # Add AI response
                ai_message = {
                    'role': 'assistant',
                    'content': response.get('message', ''),
                    'timestamp': datetime.now().strftime('%H:%M'),
                    'model': model,
                    'proactive_insights': response.get('proactive_insights', []),
                    'suggestions': response.get('suggestions', [])
                }
                
                st.session_state.messages.append(ai_message)
                
                # Trigger rerender
                st.rerun()
                
            except Exception as e:
                error_message = {
                    'role': 'assistant',
                    'content': f"Sorry, I encountered an error: {str(e)}",
                    'timestamp': datetime.now().strftime('%H:%M'),
                    'model': model
                }
                st.session_state.messages.append(error_message)
                st.rerun()
    
    def _handle_file_upload(self, uploaded_file, model: str):
        """Handle file upload and analysis"""
        try:
            content = uploaded_file.read().decode('utf-8')
            
            file_message = {
                'role': 'user',
                'content': f"📎 Uploaded file: {uploaded_file.name}\n\n```{content[:1000]}{'...' if len(content) > 1000 else ''}```",
                'timestamp': datetime.now().strftime('%H:%M'),
                'model': model
            }
            
            if 'messages' not in st.session_state:
                st.session_state.messages = []
            st.session_state.messages.append(file_message)
            
            # Analyze file
            analysis_prompt = f"Please analyze this {uploaded_file.name} file and provide insights."
            asyncio.create_task(self._handle_user_message(analysis_prompt, model))
            
        except Exception as e:
            st.error(f"Failed to process file: {e}")
    
    def render_proactive_insights(self):
        """Render dedicated proactive insights page"""
        st.markdown("## 💡 Proactive Insights")
        
        if st.button("🔄 Generate New Insights", help="Analyze project and generate new insights"):
            with st.spinner("Analyzing your project..."):
                insights = asyncio.run(master_sommelier.generate_proactive_insights())
                st.session_state.proactive_insights = insights
        
        if st.session_state.get('proactive_insights'):
            insights = st.session_state.proactive_insights
            
            for i, insight in enumerate(insights):
                priority_color = {
                    'high': '#EF4444',
                    'medium': '#F59E0B',
                    'low': '#10B981'
                }.get(insight.priority, '#666')
                
                with st.expander(f"{insight.type.title()}: {insight.title}", expanded=i == 0):
                    st.markdown(f"""
                    <div style="padding: 1rem; border-radius: 8px; 
                               background-color: {priority_color}20; border-left: 4px solid {priority_color};">
                        <h4 style="color: {priority_color}; margin-top: 0;">{insight.title}</h4>
                        <p>{insight.description}</p>
                        <p><strong>Confidence:</strong> {insight.confidence:.2f}</p>
                        <p><strong>Priority:</strong> {insight.priority.upper()}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if insight.action_items:
                        st.markdown("**📋 Action Items:**")
                        for item in insight.action_items:
                            st.checkbox(item, key=f"action_{i}_{item}")
        else:
            st.info("No insights generated yet. Click 'Generate New Insights' to analyze your project.")
    
    def render_knowledge_search(self):
        """Render knowledge base search interface"""
        st.markdown("## 🔍 Knowledge Base Search")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            search_query = st.text_input("Search knowledge base:", placeholder="Enter keywords...")
        
        with col2:
            category = st.selectbox("Category:", ["All", "sommelier", "security", "ui", "code", "general"])
        
        if search_query and st.button("🔍 Search"):
            with st.spinner("Searching..."):
                cat_filter = None if category == "All" else category
                results = knowledge_manager.search(search_query, cat_filter, limit=20)
                
                if results:
                    st.markdown(f"### Found {len(results)} results:")
                    
                    for i, entry in enumerate(results):
                        with st.expander(f"{entry.category.title()}: {entry.id[:50]}...", expanded=i == 0):
                            st.markdown(f"**Confidence:** {entry.confidence:.2f}")
                            st.markdown(f"**Source:** {entry.source}")
                            st.markdown(f"**Created:** {entry.created_at}")
                            st.markdown(f"**Tags:** {', '.join(entry.tags)}")
                            
                            st.markdown("**Content:**")
                            if isinstance(entry.content, dict):
                                st.json(entry.content)
                            else:
                                st.markdown(str(entry.content))
                else:
                    st.info("No results found. Try different keywords.")
    
    def render_statistics(self):
        """Render detailed statistics page"""
        st.markdown("## 📊 Knowledge Base Statistics")
        
        stats = knowledge_manager.get_stats()
        
        # Overview metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Entries", stats.get('total_entries', 0))
        
        with col2:
            st.metric("Avg Confidence", f"{stats.get('average_confidence', 0):.3f}")
        
        with col3:
            st.metric("Recent (7d)", stats.get('recent_entries', 0))
        
        with col4:
            st.metric("Categories", len(stats.get('by_category', {})))
        
        # Category breakdown
        if stats.get('by_category'):
            st.markdown("### 📈 Entries by Category")
            
            import pandas as pd
            import plotly.express as px
            
            df = pd.DataFrame(list(stats['by_category'].items()), columns=['Category', 'Count'])
            
            fig = px.bar(df, x='Category', y='Count', title="Knowledge Base Distribution")
            st.plotly_chart(fig, use_container_width=True)
            
            # Table view
            st.markdown("### 📋 Detailed Breakdown")
            st.dataframe(df, hide_index=True)
    
    def run(self):
        """Main application runner"""
        st.set_page_config(
            page_title="🤖 AI Chat - Master Sommelier",
            page_icon="🍷",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # Custom CSS
        st.markdown("""
        <style>
            .stTextInput > div > div > input {
                border-radius: 20px;
                padding: 12px 16px;
            }
            
            .stButton > button {
                border-radius: 8px;
                transition: all 0.3s ease;
            }
            
            .stButton > button:hover {
                transform: translateY(-2px);
                box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            }
            
            .main-header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                font-weight: bold;
            }
        </style>
        """, unsafe_allow_html=True)
        
        # Initialize session state
        if 'messages' not in st.session_state:
            st.session_state.messages = []
        if 'session_id' not in st.session_state:
            st.session_state.session_id = datetime.now().timestamp()
        
        # Render sidebar
        selected_model = self.render_sidebar()
        st.session_state.selected_model = selected_model
        
        # Main content area
        if st.session_state.get('show_proactive'):
            self.render_proactive_insights()
            if st.button("← Back to Chat"):
                st.session_state.show_proactive = False
                st.rerun()
        elif st.session_state.get('show_stats'):
            self.render_statistics()
            if st.button("← Back to Chat"):
                st.session_state.show_stats = False
                st.rerun()
        elif st.session_state.get('show_search'):
            self.render_knowledge_search()
            if st.button("← Back to Chat"):
                st.session_state.show_search = False
                st.rerun()
        else:
            self.render_chat_interface(selected_model)

# Run the application
if __name__ == "__main__":
    app = NotegptChatInterface()
    app.run()
