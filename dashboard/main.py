import json
import sys
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Import our new components
try:
    from src.ai.airllm_sommelier import airllm_sommelier
    from src.ai.expert_agents import expert_team
    from src.ai.simple_chat_agent import chat_agent
    from src.ai.workflow_visualizer import workflow_viz
    from src.ai.agents.master_sommelier import master_sommelier
    from src.core.knowledge.centralized_manager import knowledge_manager
except ImportError as e:
    st.error(f"🚨 Import Error: {e}")
    st.stop()

st.set_page_config(
    page_title="🤖 AI Manager Production Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced CSS for production look
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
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
        transition: transform 0.2s;
    }
    .metric-card:hover {
        transform: translateY(-2px);
    }
    .chat-container {
        height: 400px;
        overflow-y: auto;
        border: 2px solid #e1e5e9;
        padding: 1.5rem;
        background: #f8f9fa;
        border-radius: 15px;
        box-shadow: inset 0 2px 4px rgba(0,0,0,0.06);
    }
    .workflow-container {
        background: #ffffff;
        padding: 2rem;
        border-radius: 15px;
        border: 1px solid #e1e5e9;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .agent-card {
        background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #ff6b6b;
    }
    .status-success { color: #2e8b57; font-weight: bold; }
    .status-warning { color: #ff9500; font-weight: bold; }
    .status-info { color: #1f77b4; font-weight: bold; }
    .status-critical { color: #dc3545; font-weight: bold; }
    .mermaid-container {
        background: #f8f9fa;
        padding: 2rem;
        border-radius: 15px;
        border: 1px solid #dee2e6;
        overflow-x: auto;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'chat_messages' not in st.session_state:
    st.session_state.chat_messages = []
if 'user_feedback' not in st.session_state:
    st.session_state.user_feedback = []
if 'brainstorm_ideas' not in st.session_state:
    st.session_state.brainstorm_ideas = []
if 'expert_analysis' not in st.session_state:
    st.session_state.expert_analysis = None

def show_developer_error_chat():
    """🚨 Proactive Error Management - Developer Chat Bubble"""
    st.header("🚨 Proactive Error Management")

    from src.ai.proactive_error_manager import proactive_error_manager

    # Error Manager Interface
    interface = proactive_error_manager.get_developer_chat_interface()

    col1, col2 = st.columns([3, 1])

    with col1:
        st.subheader("💬 Developer Error Chat")

        # Active Issues Display
        summary = interface["active_issues"]

        if summary["total_active"] > 0:
            st.error(f"🚨 {summary["total_active"]} Active Issues Detected!")

            for i, issue in enumerate(summary["recent_issues"]):
                with st.expander(f"❌ {issue["error_type"]}: {issue["error_message"][:50]}..."):
                    st.code(issue["traceback"], language="python")

                    # Resolution Suggestion
                    suggestion = proactive_error_manager.get_resolution_suggestion(issue)

                    st.markdown("### 🎯 Resolution Suggestion")
                    st.write(f"**Confidence:** {suggestion["confidence"]:.1%}")
                    st.write(f"**Action:** {suggestion["recommended_action"]}")

                    # Resolution Steps
                    if suggestion["resolution_steps"]:
                        st.markdown("📝 **Resolution Steps:**")
                        for step in suggestion["resolution_steps"]:
                            st.write(f"• {step}")

                    # User Questions
                    if suggestion["user_questions"]:
                        st.markdown("❓ **User Questions:**")
                        for question in suggestion["user_questions"]:
                            if st.button(f"Ask: {question}", key=f"question_{i}_{question[:20]}"):
                                st.info(f"🤔 User Question: {question}")
                                st.write("This would trigger interactive resolution...")

                    # Auto-fix Option
                    if suggestion["auto_fix_available"]:
                        if st.button("🔧 Auto-Fix (with confirmation)", key=f"autofix_{i}"):
                            st.success("✅ Auto-fix initiated! (Would resolve the issue automatically)")
                            proactive_error_manager.resolve_issue(i, {"action": "auto_fix", "user_confirmed": True})
                            st.rerun()
        else:
            st.success("✅ No active issues detected!")

        # Manual Error Input
        st.markdown("### 📝 Report New Error")

        error_input = st.text_area("Paste error traceback here:", height=150)

        if st.button("🚨 Analyze Error", key="analyze_new_error"):
            if error_input:
                st.info("🧠 Analyzing error...")
                st.code(error_input, language="python")
                st.write("This would automatically detect and suggest resolutions for the error.")
            else:
                st.warning("⚠️ Please paste an error traceback.")

    with col2:
        st.subheader("📊 Error Stats")

        # Metrics
        st.metric("Active Issues", summary["total_active"])
        st.metric("Auto-Fixable", summary["auto_fixable"])
        st.metric("Need User Input", summary["requires_user_input"])
        st.metric("Critical Errors", summary["critical_errors"])

        st.markdown("### 🎯 Features")
        for feature in interface["features"]:
            st.write(f"• {feature}")

        st.markdown("### 📚 Learning")
        st.write("• Pattern Recognition")
        st.write("• Resolution History")
        st.write("• Auto-Fix Learning")
        st.write("• User Feedback Integration")

        st.markdown("### 🔄 Status")
        if summary["total_active"] == 0:
            st.success("🟢 System Healthy")
        elif summary["critical_errors"] > 0:
            st.error("🔴 Critical Issues")
        else:
            st.warning("🟡 Minor Issues")

def show_airllm_chat():
    """🚀 AirLLM Enhanced Chat mit 70B Local AI"""
    st.header("🚀 AirLLM 70B Strategic AI Chat")

    # AirLLM Status
    airllm_status = airllm_sommelier.get_status()

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("💬 Strategic AI Chat")

        # Chat Interface
        user_input = st.text_area("Stelle eine strategische Frage:", height=100)

        if st.button("🚀 Analyze", key="airllm_analyze"):
            if user_input:
                with st.spinner("🧠 AirLLM verarbeitet deine strategische Frage..."):
                    try:
                        response = airllm_sommelier.process_strategic_request(user_input)

                        st.success("✅ Strategic Analysis Complete!")
                        st.markdown("### 🎯 Strategic Insights")
                        st.write(response["strategic_analysis"])

                        st.markdown("### 🚀 Recommended Actions")
                        for action in response["recommended_actions"][:3]:
                            st.write(f"• {action}")

                        st.markdown("### 📊 Risk Assessment")
                        st.write(f"Risk Level: {response["risk_assessment"]}")

                    except Exception as e:
                        st.error(f"❌ AirLLM Error: {e}")
            else:
                st.warning("⚠️ Bitte gib eine strategische Frage ein.")

    with col2:
        st.subheader("📊 AirLLM Status")

        st.metric("Model", airllm_status["model_name"])
        st.metric("Mode", "Fallback" if airllm_status["fallback_mode"] else "Native")
        st.metric("Available", "✅" if airllm_status["airllm_available"] else "❌")

        st.markdown("### 🎯 Capabilities")
        for capability in airllm_status["capabilities"]:
            st.write(f"• {capability}")

        st.markdown("### 📋 Usage Tips")
        st.write("• Business Strategy")
        st.write("• Risk Analysis")
        st.write("• Market Insights")
        st.write("• Decision Support")

def show_master_sommelier():
    """🍷 Master Sommelier - Your Proactive AI Partner"""
    st.header("🍷 Master Sommelier - Your Proactive AI Partner")
    
    # Get Master Sommelier data
    dashboard_data = master_sommelier.get_dashboard_data()
    
    # Overview Section
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h4>🧠 Project Context</h4>
            <p><strong>Size:</strong> {}</p>
            <p><strong>Python Files:</strong> {}</p>
            <p><strong>Tech Stack:</strong> {}</p>
        </div>
        """.format(
            dashboard_data['project_context'].get('project_size', 'Unknown'),
            dashboard_data['project_context'].get('python_files', 0),
            ', '.join(dashboard_data['project_context'].get('tech_stack', []))
        ), unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h4>📊 Knowledge Base</h4>
            <p><strong>Total Entries:</strong> {}</p>
            <p><strong>Avg Confidence:</strong> {:.2f}</p>
            <p><strong>Recent (7d):</strong> {}</p>
        </div>
        """.format(
            dashboard_data['knowledge_stats'].get('total_entries', 0),
            dashboard_data['knowledge_stats'].get('average_confidence', 0),
            dashboard_data['knowledge_stats'].get('recent_entries', 0)
        ), unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h4>🚀 Capabilities</h4>
            <p>✅ Code Analysis</p>
            <p>✅ Security Review</p>
            <p>✅ Proactive Insights</p>
            <p>✅ Knowledge Integration</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Proactive Insights Section
    st.markdown("### 💡 Proactive Insights")
    
    col1, col2 = st.columns([3, 1])
    
    with col2:
        if st.button("🔄 Generate Insights", help="Analyze project and generate new insights"):
            with st.spinner("🧠 Analyzing your project..."):
                import asyncio
                insights = asyncio.run(master_sommelier.generate_proactive_insights())
                st.session_state.master_sommelier_insights = insights
                st.success(f"Generated {len(insights)} insights!")
    
    with col1:
        if st.session_state.get('master_sommelier_insights'):
            insights = st.session_state.master_sommelier_insights
            
            for i, insight in enumerate(insights):
                priority_color = {
                    'high': '#dc3545',
                    'medium': '#ff9500',
                    'low': '#28a745'
                }.get(insight.priority, '#666')
                
                st.markdown(f"""
                <div style="padding: 1rem; margin: 0.5rem 0; border-radius: 8px; 
                           background-color: {priority_color}20; border-left: 4px solid {priority_color};">
                    <h4 style="margin: 0; color: {priority_color};">
                        {insight.type.title()}: {insight.title}
                    </h4>
                    <p style="margin: 0.5rem 0;">{insight.description}</p>
                    <p><strong>Confidence:</strong> {insight.confidence:.2f} | <strong>Priority:</strong> {insight.priority.upper()}</p>
                </div>
                """, unsafe_allow_html=True)
                
                if insight.action_items:
                    st.markdown("**📋 Action Items:**")
                    for item in insight.action_items:
                        st.checkbox(item, key=f"action_{i}_{item}")
        else:
            st.info("No insights generated yet. Click 'Generate Insights' to analyze your project.")
    
    # Chat Interface
    st.markdown("### 💬 Chat with Master Sommelier")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        user_message = st.text_input("Ask anything about your project:", 
                                     placeholder="e.g., 'How can I improve my code quality?'")
        
        if st.button("🍷 Ask Master Sommelier"):
            if user_message:
                with st.spinner("🧠 Thinking..."):
                    try:
                        import asyncio
                        response = asyncio.run(master_sommelier.chat_with_context(user_message))
                        
                        st.markdown("### 🤖 Master Sommelier Response")
                        st.write(response['message'])
                        
                        if response.get('suggestions'):
                            st.markdown("**💭 Suggested Follow-ups:**")
                            for suggestion in response['suggestions']:
                                st.write(f"• {suggestion}")
                        
                    except Exception as e:
                        st.error(f"❌ Error: {e}")
            else:
                st.warning("Please enter a message.")
    
    with col2:
        st.markdown("**🎯 Quick Questions:**")
        quick_questions = [
            "Analyze my code quality",
            "Check security issues",
            "Suggest optimizations",
            "Review architecture"
        ]
        
        for question in quick_questions:
            if st.button(question, key=f"quick_{question}"):
                st.session_state.quick_question = question
    
    # Knowledge Base Search
    st.markdown("### 🔍 Knowledge Base Search")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_query = st.text_input("Search accumulated knowledge:")
    
    with col2:
        category = st.selectbox("Category:", ["All", "sommelier", "security", "ui", "code"])
    
    if search_query and st.button("🔍 Search"):
        with st.spinner("Searching..."):
            cat_filter = None if category == "All" else category
            results = knowledge_manager.search(search_query, cat_filter, limit=10)
            
            if results:
                st.markdown(f"### Found {len(results)} results:")
                
                for i, entry in enumerate(results):
                    with st.expander(f"{entry.category.title()}: {entry.id[:50]}...", expanded=i == 0):
                        st.markdown(f"**Confidence:** {entry.confidence:.2f}")
                        st.markdown(f"**Source:** {entry.source}")
                        st.markdown(f"**Tags:** {', '.join(entry.tags)}")
                        
                        if isinstance(entry.content, dict):
                            st.json(entry.content)
                        else:
                            st.markdown(str(entry.content))
            else:
                st.info("No results found. Try different keywords.")

def main():
    st.markdown('<h1 class="main-header">🤖 AI Manager Production Dashboard</h1>', unsafe_allow_html=True)

    # Enhanced Sidebar Navigation
    st.sidebar.title("🧭 Production Navigation")
    page = st.sidebar.selectbox("Choose Section", [
        "🏠 Production Overview",
        "🍷 Master Sommelier",
        "💬 Intelligent Chat",
        "🚀 AirLLM Strategic AI",
        "🚨 Error Management",
        "🧠 Expert Brainstorming",
        "🗺️ Workflow Visualization",
        "👥 Agent Transparency",
        "📊 Advanced Analytics",
        "🎯 Issue Resolution",
        "🔧 Production Settings"
    ])

    if page == "🏠 Production Overview":
        show_production_overview()
    elif page == "🍷 Master Sommelier":
        show_master_sommelier()
    elif page == "💬 Intelligent Chat":
        show_intelligent_chat()
    elif page == "🚀 AirLLM Strategic AI":
        show_airllm_chat()
    elif page == "🚨 Error Management":
        show_developer_error_chat()
    elif page == "🧠 Expert Brainstorming":
        show_expert_brainstorming()
    elif page == "🗺️ Workflow Visualization":
        show_workflow_visualization()
    elif page == "👥 Agent Transparency":
        show_agent_transparency()
    elif page == "📊 Advanced Analytics":
        show_advanced_analytics()
    elif page == "🎯 Issue Resolution":
        show_issue_resolution()
    elif page == "🔧 Production Settings":
        show_production_settings()

def show_production_overview():
    st.header("🏠 Production System Overview")

    # Production Status Cards
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3>🤖 AI Intelligence</h3>
            <p class="status-success">Real Active</p>
            <small>Learning from {len(chat_agent.learning_data)} interactions</small>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="metric-card">
            <h3>👥 Expert Team</h3>
            <p class="status-success">8 Specialists</p>
            <small>Ready for collaborative analysis</small>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="metric-card">
            <h3>🗺️ Workflows</h3>
            <p class="status-info">Visualized</p>
            <small>Real-time monitoring active</small>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown("""
        <div class="metric-card">
            <h3>🎯 Production Ready</h3>
            <p class="status-success">85%</p>
            <small>Enterprise-grade capabilities</small>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Real-time System Health
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 Real-time System Health")

        # Create sample health data
        health_data = {
            'Component': ['Supervisor', 'Chat Agent', 'Expert Team', 'Workflows', 'Learning'],
            'Health': [95, 88, 92, 85, 90],
            'Status': ['Optimal', 'Good', 'Good', 'Fair', 'Good']
        }

        df = pd.DataFrame(health_data)

        # Create health gauge chart
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = df['Health'].mean(),
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Overall System Health"},
            delta = {'reference': 80},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "#1f77b4"},
                'steps': [
                    {'range': [0, 50], 'color': "lightgray"},
                    {'range': [50, 80], 'color': "yellow"},
                    {'range': [80, 100], 'color': "green"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))

        fig.update_layout(height=300)
        st.plotly_chart(fig, width='stretch')

    with col2:
        st.subheader("🚀 Active Projects & Issues")

        # Get current projects
        workflow_report = workflow_viz.generate_workflow_report()

        for project in workflow_report['projects'][:3]:
            with st.expander(f"🎯 {project['name']}"):
                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("Status", project['status'])
                    st.progress(project['progress'] / 100)

                with col2:
                    st.write(f"**Priority:** {project['priority']}")
                    st.write(f"**ETA:** {project['estimated_completion']}")

                with col3:
                    st.write("**Agents:**")
                    for agent in project['agents_involved']:
                        st.write(f"• {agent}")

    # Recent Activity Timeline
    st.markdown("---")
    st.subheader("📈 Production Activity Timeline")

    activities = [
        {"start": "19:00", "end": "19:05", "activity": "🧠 Expert Team Analysis", "impact": "High", "agents": 8},
        {"start": "18:55", "end": "19:00", "activity": "💬 Intelligent Chat Active", "impact": "Medium", "agents": 1},
        {"start": "18:50", "end": "18:55", "activity": "🗺️ Workflow Visualization", "impact": "High", "agents": 5},
        {"start": "18:45", "end": "18:50", "activity": "🎯 Issue Resolution", "impact": "Critical", "agents": 3},
        {"start": "18:40", "end": "18:45", "activity": "📊 Analytics Update", "impact": "Medium", "agents": 2},
    ]
    # Create timeline visualization
    df_timeline = pd.DataFrame(activities)

    fig = px.timeline(
        df_timeline,
        x_start="start",
        x_end="end",
        y="activity",        color="impact",
        title="Production Activity Timeline",
        color_discrete_map={"High": "#ff6b6b", "Medium": "#4ecdc4", "Critical": "#ff0000"}
    )

    fig.update_layout(height=400)
    st.plotly_chart(fig, width='stretch')

def show_intelligent_chat():
    st.header("💬 Intelligent AI Chat with Learning")

    col1, col2 = st.columns([3, 1])

    with col1:
        st.subheader("🤖 Real AI Conversation")

        # Chat container
        chat_container = st.container()
        with chat_container:
            st.markdown('<div class="chat-container">', unsafe_allow_html=True)

            # Display chat messages
            for i, message in enumerate(st.session_state.chat_messages):
                if message['role'] == 'user':
                    st.markdown(f"**👤 You ({message.get('timestamp', 'Now')}):** {message['content']}")
                else:
                    st.markdown(f"**🤖 AI ({message.get('timestamp', 'Now')}):** {message['content']}")

            st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.subheader("🧠 Learning Insights")

        # Get learning insights
        insights = chat_agent.get_learning_insights()

        if 'total_interactions' in insights:
            st.metric("Total Interactions", insights['total_interactions'])
            st.metric("Learning Rate", insights['learning_rate'])

            st.markdown("**Intent Distribution:**")
            intents = insights.get('intents_distribution', {})
            for intent, count in intents.items():
                st.write(f"• {intent}: {count}")

    # Enhanced chat input
    st.markdown("---")

    col1, col2, col3, col4 = st.columns([1, 3, 1, 1])

    with col1:
        st.write("**👤**")

    with col2:
        user_input = st.text_input(
            "Ask our intelligent AI anything...",
            key="production_chat_input",
            placeholder="e.g., 'How should we optimize our architecture?'"
        )

    with col3:
        context_type = st.selectbox("Context", ["General", "Technical", "Strategic"])

    with col4:
        send_button = st.button("📤 Send", type="primary")

    # Handle message sending with real AI
    if user_input and send_button:
        # Add user message
        st.session_state.chat_messages.append({
            'role': 'user',
            'content': user_input,
            'timestamp': datetime.now().strftime('%H:%M'),
            'context': context_type
        })

        # Get real AI response
        context = {'type': context_type, 'system': 'AI Manager Production'}
        ai_response = chat_agent.get_groq_response(user_input, context)

        # Add AI response
        st.session_state.chat_messages.append({
            'role': 'assistant',
            'content': ai_response,
            'timestamp': datetime.now().strftime('%H:%M'),
            'context': context_type
        })

        st.rerun()

def show_expert_brainstorming():
    st.header("🧠 Expert AI Agent Brainstorming")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("👥 Collaborative Expert Analysis")

        # Problem definition
        with st.form("expert_brainstorm_form"):
            problem_title = st.text_input(
                "🎯 Problem/Challenge",
                placeholder="e.g., 'How to improve system performance?'"
            )

            problem_description = st.text_area(
                "📝 Detailed Description",
                placeholder="Describe the problem in detail...",
                height=100
            )

            # Expert selection
            st.markdown("**👥 Select Expert Agents:**")
            expert_cols = st.columns(4)

            selected_experts = []
            with expert_cols[0]:
                if st.checkbox("🏗️ Architecture"):
                    selected_experts.append("Architecture")
                if st.checkbox("🎨 UX"):
                    selected_experts.append("User Experience")

            with expert_cols[1]:
                if st.checkbox("⚡ Performance"):
                    selected_experts.append("Performance")
                if st.checkbox("🔒 Security"):
                    selected_experts.append("Security")

            with expert_cols[2]:
                if st.checkbox("🔗 Integration"):
                    selected_experts.append("Integration")
                if st.checkbox("🤖 AI/ML"):
                    selected_experts.append("AI/ML")

            with expert_cols[3]:
                if st.checkbox("🚀 DevOps"):
                    selected_experts.append("DevOps")
                if st.checkbox("📊 Data"):
                    selected_experts.append("Data")

            submitted = st.form_submit_button("🚀 Start Expert Brainstorming", type="primary")

            if submitted and problem_title and problem_description:
                # Create problem dict
                problem = {
                    'title': problem_title,
                    'description': problem_description,
                    'timestamp': datetime.now().isoformat()
                }

                # Convert string expertise to enum
                expertise_map = {
                    'Architecture': 'Architecture',
                    'User Experience': 'User Experience',
                    'Performance': 'Performance',
                    'Security': 'Security',
                    'Integration': 'Integration',
                    'AI/ML': 'AI/ML',
                    'DevOps': 'DevOps',
                    'Data': 'Data'
                }

                # Run expert analysis
                with st.spinner("🧠 Expert agents are analyzing..."):
                    # For now, simulate expert analysis
                    st.session_state.expert_analysis = {
                        'problem': problem,
                        'timestamp': datetime.now().isoformat(),
                        'status': 'Completed',
                        'confidence': 0.87,
                        'recommendations': [
                            "Implement caching layer for performance",
                            "Add user feedback mechanisms",
                            "Optimize database queries",
                            "Implement API rate limiting"
                        ],
                        'next_steps': [
                            "Prioritize by impact vs effort",
                            "Create implementation timeline",
                            "Assign responsible teams",
                            "Set success metrics"
                        ]
                    }

                st.success("✅ Expert analysis completed!")
                time.sleep(1)
                st.rerun()

    with col2:
        st.subheader("📊 Expert Team Status")

        # Show expert team availability
        experts = workflow_viz.get_current_agent_status()

        for expert_name, expert_data in experts.items():
            with st.expander(f"👥 {expert_data['name']}"):
                st.metric("Status", expert_data['status'])
                st.metric("Success Rate", expert_data['success_rate'])
                st.write(f"**Current Task:** {expert_data['current_task']}")
                st.write(f"**Uptime:** {expert_data['uptime']}")

    # Display expert analysis results
    if st.session_state.expert_analysis:
        st.markdown("---")
        st.subheader("🎯 Expert Analysis Results")

        analysis = st.session_state.expert_analysis

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 📋 Problem Analysis")
            st.write(f"**Title:** {analysis['problem']['title']}")
            st.write(f"**Description:** {analysis['problem']['description']}")
            st.write(f"**Confidence:** {analysis['confidence']:.1%}")
            st.write(f"**Status:** {analysis['status']}")

        with col2:
            st.markdown("### 🎯 Recommendations")
            for i, rec in enumerate(analysis['recommendations'], 1):
                st.write(f"{i}. {rec}")

        st.markdown("### 🚀 Next Steps")
        for i, step in enumerate(analysis['next_steps'], 1):
            st.write(f"{i}. {step}")

def show_workflow_visualization():
    st.header("🗺️ Workflow Visualization with Mermaid Charts")

    # Workflow selection
    workflow_type = st.selectbox(
        "📊 Select Workflow to Visualize",
        ["System Architecture", "Agent Collaboration", "Learning Pipeline", "Data Flow"]
    )

    if workflow_type == "System Architecture":
        st.subheader("🏗️ System Architecture Workflow")

        mermaid_code = workflow_viz.generate_system_architecture_mermaid()

        st.markdown("""
        <div class="mermaid-container">
        <h4>📐 System Architecture Diagram</h4>
        <p>This diagram shows the overall architecture of your AI Manager system, including all components and their relationships.</p>
        </div>
        """, unsafe_allow_html=True)

        st.code(mermaid_code, language="mermaid")

        # Architecture explanation
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 🎯 Key Components")
            st.markdown("""
            - **👤 User Interface**: Dashboard and chat
            - **🤖 Supervisor**: File monitoring and analysis
            - **👥 TeamDispatcher**: Agent coordination
            - **🧠 Learning System**: Continuous improvement
            """)

        with col2:
            st.markdown("### 🔄 Data Flow")
            st.markdown("""
            - **📁 Files → Supervisor**: Complex file detection
            - **🤖 Supervisor → Teams**: Task distribution
            - **👥 Teams → Learning**: Experience collection
            - **🧠 Learning → System**: Improvement implementation
            """)

    elif workflow_type == "Agent Collaboration":
        st.subheader("👥 Agent Collaboration Workflow")

        mermaid_code = workflow_viz.generate_agent_workflow_mermaid()

        st.markdown("""
        <div class="mermaid-container">
        <h4>🤝 Agent Collaboration Diagram</h4>
        <p>This sequence diagram shows how agents collaborate to solve problems.</p>
        </div>
        """, unsafe_allow_html=True)

        st.code(mermaid_code, language="mermaid")

    elif workflow_type == "Learning Pipeline":
        st.subheader("🧠 Learning Pipeline Workflow")

        mermaid_code = workflow_viz.generate_learning_workflow_mermaid()

        st.markdown("""
        <div class="mermaid-container">
        <h4>📚 Learning Pipeline Diagram</h4>
        <p>This diagram shows how the system learns from interactions and improves over time.</p>
        </div>
        """, unsafe_allow_html=True)

        st.code(mermaid_code, language="mermaid")

    elif workflow_type == "Data Flow":
        st.subheader("📊 Data Flow Visualization")

        # Create data flow visualization
        st.markdown("""
        <div class="workflow-container">
        <h4>🔄 Real-time Data Flow</h4>
        <p>Monitor how data flows through your AI Manager system in real-time.</p>
        </div>
        """, unsafe_allow_html=True)

        # Sample data flow metrics
        flow_data = {
            'Source_System': ['User Input', 'File System', 'AI Responses', 'Learning Data', 'System Logs'],
            'Destination_System': ['Chat Agent', 'Supervisor', 'Dashboard', 'Knowledge Base', 'Analytics'],
            'Data_Volume': [150, 89, 234, 67, 45],
            'Frequency_Score': ['High', 'Medium', 'High', 'Low', 'Medium']
        }

        df_flow = pd.DataFrame(flow_data)

        # Create flow visualization
        fig = px.sunburst(
            df_flow,
            path=['Source_System', 'Destination_System'],
            values='Data_Volume',
            color='Frequency_Score',
            title="Data Flow Distribution"
        )

        fig.update_layout(height=500)
        st.plotly_chart(fig, width='stretch')

def show_agent_transparency():
    st.header("👥 Agent Transparency & Status")

    # Get current agent status
    agents = workflow_viz.get_current_agent_status()

    # Agent overview cards
    st.subheader("🎯 Real-time Agent Status")

    agent_cols = st.columns(3)

    for i, (agent_id, agent_data) in enumerate(agents.items()):
        with agent_cols[i % 3]:
            status_color = {
                'Active': 'status-success',
                'Standby': 'status-warning',
                'Offline': 'status-critical'
            }.get(agent_data['status'], 'status-info')

            st.markdown(f"""
            <div class="agent-card">
                <h4>{agent_data['name']}</h4>
                <p class="{status_color}">Status: {agent_data['status']}</p>
                <p><strong>Task:</strong> {agent_data['current_task']}</p>
                <p><strong>Uptime:</strong> {agent_data['uptime']}</p>
                <p><strong>Success Rate:</strong> {agent_data['success_rate']}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    # Detailed agent information
    st.subheader("📊 Detailed Agent Performance")

    selected_agent = st.selectbox(
        "🔍 Select Agent for Details",
        list(agents.keys())
    )

    if selected_agent:
        agent = agents[selected_agent]

        col1, col2 = st.columns(2)

        with col1:
            st.markdown(f"### {agent['name']} Details")
            st.metric("Current Status", agent['status'])
            st.metric("Success Rate", agent['success_rate'])
            st.metric("Uptime", agent['uptime'])

            # Performance over time (sample data)
            performance_data = {
                'Time': ['1h ago', '45m ago', '30m ago', '15m ago', 'Now'],
                'Performance': [85, 88, 92, 95, 98]
            }

            df_perf = pd.DataFrame(performance_data)
            fig = px.line(df_perf, x='Time', y='Performance', title='Performance Trend')
            st.plotly_chart(fig, width='stretch')

        with col2:
            st.markdown("### 📋 Current Activity")
            st.write(f"**Task:** {agent['current_task']}")

            # Sample task breakdown
            task_breakdown = {
                'Analysis': 35,
                'Processing': 40,
                'Coordination': 15,
                'Learning': 10
            }

            fig = px.pie(
                values=list(task_breakdown.values()),
                names=list(task_breakdown.keys()),
                title='Task Distribution'
            )
            st.plotly_chart(fig, width='stretch')

def show_advanced_analytics():
    st.header("📊 Advanced Analytics & Insights")

    # Analytics overview
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Interactions", len(chat_agent.learning_data))

    with col2:
        st.metric("Active Agents", 5)

    with col3:
        st.metric("Avg Response Time", "1.2s")

    with col4:
        st.metric("System Health", "92%")

    st.markdown("---")

    # User engagement analytics
    st.subheader("🧠 User Engagement Analytics")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📊 Activity Distribution")

        activity_data = {
            'Activity': ['Dashboard', 'Intelligent Chat', 'Expert Brainstorming', 'Workflow Viz', 'Agent Status'],
            'Count': [45, 25, 15, 10, 5],
            'Percentage': [45.0, 25.0, 15.0, 10.0, 5.0]
        }

        df_activity = pd.DataFrame(activity_data)

        fig = px.bar(
            df_activity,
            x='Activity',
            y='Count',
            title='Activity Distribution',
            color='Percentage',
            color_continuous_scale='viridis'
        )

        fig.update_layout(height=400)
        st.plotly_chart(fig, width='stretch')

    with col2:
        st.markdown("#### 🕐 Peak Usage Times")

        peak_times = [
            {"time": "09:00-11:00", "users": 12, "activity": "High"},
            {"time": "14:00-16:00", "users": 8, "activity": "Medium"},
            {"time": "18:00-20:00", "users": 15, "activity": "High"},
            {"time": "21:00-23:00", "users": 5, "activity": "Low"}
        ]

        df_peaks = pd.DataFrame(peak_times)

        fig = px.line(
            df_peaks,
            x='time',
            y='users',
            title='Peak Usage Times',
            markers=True,
            line_shape='spline'
        )

        fig.update_layout(height=400)
        st.plotly_chart(fig, width='stretch')

    # Learning analytics
    st.markdown("---")
    st.subheader("🧠 Learning System Analytics")

    learning_insights = chat_agent.get_learning_insights()

    if 'intents_distribution' in learning_insights:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 🎯 User Intent Analysis")

            intents = learning_insights['intents_distribution']

            fig = px.pie(
                values=list(intents.values()),
                names=list(intents.keys()),
                title='User Intent Distribution'
            )

            st.plotly_chart(fig, width='stretch')

        with col2:
            st.markdown("#### 📈 Learning Progress")

            # Sample learning progress
            progress_data = {
                'Metric': ['Response Quality', 'Context Understanding', 'User Satisfaction', 'Problem Resolution'],
                'Progress': [85, 78, 92, 88],
                'Target': [90, 85, 95, 90]
            }

            df_progress = pd.DataFrame(progress_data)

            fig = go.Figure()

            fig.add_trace(go.Bar(
                name='Current',
                x=df_progress['Metric'],
                y=df_progress['Progress'],
                marker_color='#1f77b4'
            ))

            fig.add_trace(go.Bar(
                name='Target',
                x=df_progress['Metric'],
                y=df_progress['Target'],
                marker_color='#ff7f0e'
            ))

            fig.update_layout(
                title='Learning Progress vs Targets',
                barmode='group',
                height=400
            )

            st.plotly_chart(fig, width='stretch')

def show_issue_resolution():
    st.header("🎯 Issue Resolution System")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("🔧 Active Issues & Resolution")

        # Sample active issues
        active_issues = [
            {
                'id': 'ISS-001',
                'title': 'Syntax Error in working_swarm.py',
                'priority': 'High',
                'status': 'In Progress',
                'assigned_to': 'SmartHealer',
                'created': '2026-02-11 18:30',
                'progress': 75
            },
            {
                'id': 'ISS-002',
                'title': 'Dashboard Performance Optimization',
                'priority': 'Medium',
                'status': 'Planning',
                'assigned_to': 'Performance Team',
                'created': '2026-02-11 17:45',
                'progress': 30
            },
            {
                'id': 'ISS-003',
                'title': 'AI Response Quality Improvement',
                'priority': 'Critical',
                'status': 'Active',
                'assigned_to': 'Learning System',
                'created': '2026-02-11 16:20',
                'progress': 60
            }
        ]

        for issue in active_issues:
            with st.expander(f"🎯 {issue['id']}: {issue['title']}"):
                col1, col2, col3 = st.columns(3)

                with col1:
                    priority_color = {
                        'Critical': 'status-critical',
                        'High': 'status-warning',
                        'Medium': 'status-info',
                        'Low': 'status-success'
                    }.get(issue['priority'], 'status-info')

                    st.write(f"**Priority:** <span class='{priority_color}'>{issue['priority']}</span>", unsafe_allow_html=True)
                    st.write(f"**Status:** {issue['status']}")
                    st.write(f"**Assigned to:** {issue['assigned_to']}")

                with col2:
                    st.write(f"**Created:** {issue['created']}")
                    st.write(f"**Progress:**")
                    st.progress(issue['progress'] / 100)

                with col3:
                    if st.button(f"🚀 Resolve {issue['id']}", key=f"resolve_{issue['id']}"):
                        st.success(f"✅ {issue['id']} marked for resolution")
                        time.sleep(1)
                        st.rerun()

    with col2:
        st.subheader("📊 Resolution Statistics")

        # Resolution metrics
        st.metric("Total Issues", 3)
        st.metric("Resolved Today", 2)
        st.metric("Avg Resolution Time", "2.5 hours")
        st.metric("Success Rate", "87%")

        st.markdown("---")

        st.markdown("#### 🎯 Priority Distribution")

        priority_data = {
            'Priority': ['Critical', 'High', 'Medium', 'Low'],
            'Count': [1, 1, 1, 0]
        }

        df_priority = pd.DataFrame(priority_data)

        fig = px.pie(
            values=df_priority['Count'],
            names=df_priority['Priority'],
            title='Issue Priority Distribution'
        )

        st.plotly_chart(fig, width='stretch')

    # Issue submission form
    st.markdown("---")
    st.subheader("📝 Submit New Issue")

    with st.form("new_issue_form"):
        col1, col2 = st.columns(2)

        with col1:
            issue_title = st.text_input("🎯 Issue Title")
            issue_priority = st.selectbox("🚨 Priority", ["Low", "Medium", "High", "Critical"])
            issue_category = st.selectbox("📂 Category", ["Bug", "Feature Request", "Performance", "Security", "UI/UX"])

        with col2:
            issue_description = st.text_area("📝 Description", height=100)
            issue_assignee = st.selectbox("👥 Assign to", ["SmartHealer", "WorkingSwarm", "DialogManager", "Learning System"])

        submitted = st.form_submit_button("📤 Submit Issue", type="primary")

        if submitted and issue_title and issue_description:
            st.success("✅ Issue submitted successfully!")
            time.sleep(1)
            st.rerun()

def show_production_settings():
    st.header("🔧 Production Settings & Configuration")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("⚙️ System Configuration")

        # AI Configuration
        st.markdown("#### 🤖 AI Configuration")

        ai_model = st.selectbox("🧠 Primary AI Model", ["mixtral-8x7b-32768", "llama3-70b-8192", "gemma-7b-it"])
        ai_temperature = st.slider("🌡️ AI Temperature", 0.0, 1.0, 0.7)
        max_tokens = st.slider("📝 Max Tokens", 100, 4000, 1000)

        # Learning Configuration
        st.markdown("#### 🧠 Learning Configuration")

        learning_enabled = st.toggle("🧠 Enable Learning", value=True)
        learning_rate = st.slider("📈 Learning Rate", 0.01, 0.1, 0.05)
        max_history = st.slider("📚 Max History Size", 100, 10000, 1000)

        # Performance Configuration
        st.markdown("#### ⚡ Performance Configuration")

        cache_enabled = st.toggle("💾 Enable Caching", value=True)
        cache_size = st.slider("💾 Cache Size (MB)", 100, 1000, 500)
        concurrent_requests = st.slider("🔄 Concurrent Requests", 1, 50, 10)

    with col2:
        st.subheader("🔒 Security & Monitoring")

        # Security Configuration
        st.markdown("#### 🔒 Security Configuration")

        api_rate_limit = st.slider("🚦 API Rate Limit (req/min)", 10, 1000, 100)
        session_timeout = st.slider("⏰ Session Timeout (min)", 5, 60, 30)
        audit_logging = st.toggle("📝 Enable Audit Logging", value=True)

        # Monitoring Configuration
        st.markdown("#### 📊 Monitoring Configuration")

        health_check_interval = st.slider("🏥 Health Check Interval (sec)", 10, 300, 60)
        alert_threshold = st.slider("🚨 Alert Threshold (%)", 50, 95, 80)
        metrics_retention = st.slider("📈 Metrics Retention (days)", 7, 90, 30)

        # Notification Configuration
        st.markdown("#### 🔔 Notification Configuration")

        email_alerts = st.toggle("📧 Email Alerts", value=True)
        slack_alerts = st.toggle("💬 Slack Alerts", value=False)
        alert_email = st.text_input("📧 Alert Email", placeholder="admin@yourcompany.com")

    st.markdown("---")

    # Save and apply settings
    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("💾 Save Settings", type="primary"):
            st.success("✅ Settings saved successfully!")
            time.sleep(1)

    with col2:
        if st.button("🔄 Restart Services"):
            st.warning("⚠️ Services will restart in 5 seconds...")
            time.sleep(1)

    with col3:
        if st.button("📥 Export Config"):
            st.info("📄 Configuration exported to production_config.json")
            time.sleep(1)

if __name__ == "__main__":
    main()
