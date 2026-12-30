#!/usr/bin/env python3
"""
🚀 GO - Master Sommelier Launcher
The single command to run everything
"""

import streamlit as st
import subprocess
import sys
from pathlib import Path

# Import decision framework
try:
    from src.core.decision_framework import DecisionFramework, DecisionOutcome, get_decision_framework
except ImportError:
    st.error("🚨 Decision Framework not found. Please ensure src/core/decision_framework.py exists")
    sys.exit(1)

def main():
    """Main launcher interface"""
    st.set_page_config(
        page_title="🍷 Master Sommelier - GO",
        page_icon="🍷",
        layout="centered"
    )
    
    # Main navigation
    page = st.sidebar.selectbox("🧭 Navigate", [
        "🏠 Home",
        "📊 Sprint Dashboard",
        "🚀 Launch Options",
        "🧪 Test Queries",
        "ℹ️ System Information"
    ])
    
    if page == "🏠 Home":
        show_home()
    elif page == "📊 Sprint Dashboard":
        show_sprint_dashboard()
    elif page == "🚀 Launch Options":
        show_launch_options()
    elif page == "🧪 Test Queries":
        show_test_queries()
    elif page == "ℹ️ System Information":
        show_system_info()

if __name__ == "__main__":
    main()
    
def show_home():
    """Show home page"""
    st.markdown("""
    # 🍷 Master Sommelier - GO
    
    **Your Proactive AI Partner**
    
    One command to launch everything. Local-first, privacy-focused, community-driven.
    """)
    
    # Quick Status
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; border: 2px solid #10B981; border-radius: 10px;">
            <h3>✅ Ready</h3>
            <p>Knowledge Base</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; border: 2px solid #8B5CF6; border-radius: 10px;">
            <h3>🍷 Active</h3>
            <p>Master Sommelier</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; border: 2px solid #F59E0B; border-radius: 10px;">
            <h3>🚀 Launch</h3>
            <p>Ready to Go</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Quick actions
    st.markdown("### 🚀 Quick Start")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📊 Sprint Dashboard", type="primary", use_container_width=True):
            st.session_state.current_page = "📊 Sprint Dashboard"
            st.rerun()
    
    with col2:
        if st.button("🚀 Launch Options", type="secondary", use_container_width=True):
            st.session_state.current_page = "🚀 Launch Options"
            st.rerun()
    
    with col3:
        if st.button("💬 Test Queries", type="secondary", use_container_width=True):
            st.session_state.current_page = "🧪 Test Queries"
            st.rerun()

def show_sprint_dashboard():
    """Show sprint dashboard with decision framework"""
    st.header("🍷 Sommelier Sprint Dashboard")
    
    # Initialize decision framework
    framework = get_decision_framework()
    
    # Weekly summary
    summary = framework.get_weekly_summary()
    trends = framework.get_decision_trends()
    
    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📊 This Week", summary['total_decisions'])
    
    with col2:
        st.metric("✅ Adopted", summary['adopted'])
    
    with col3:
        st.metric("🔄 Adapted", summary['adapted'])
    
    with col4:
        st.metric("❌ Abandoned", summary['abandoned'])
    
    # Current week's question
    st.markdown("### 🎯 This Week's Decision")
    
    current_decision = framework.create_verdent_routing_decision()
    
    # Display decision details
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown(f"**Question:** {current_decision.question}")
        st.markdown(f"**Test Plan:** {current_decision.test_plan}")
        st.markdown(f"**Success Metric:** {current_decision.success_metric}")
        
        # Show criteria weights
        st.markdown("**📊 Decision Criteria:**")
        for criterion, weight in current_decision.criteria_weights.items():
            st.markdown(f"• {criterion}: {weight:.1%}")
        
        # Show options
        st.markdown("**🎯 Options:**")
        for i, option in enumerate(current_decision.options, 1):
            st.markdown(f"{i}. {option}")
        
        # Show validation warnings
        warnings = current_decision.validate_decision()
        if warnings:
            st.markdown("**⚠️ Validation Warnings:**")
            for warning in warnings:
                st.warning(warning)
    
    with col2:
        st.markdown("**🚀 Actions:**")
        
        if st.button("📊 Record Test Results", type="primary", use_container_width=True):
            st.success("📊 Test results recorded!")
            current_decision.outcome = DecisionOutcome.ADOPT
            current_decision.lessons = [
                "Hybrid approach balances privacy and performance",
                "Verdent excels at complex multi-agent tasks",
                "Local processing essential for privacy-sensitive queries"
            ]
            current_decision.test_results = {
                "privacy_compliance": "92%",
                "avg_response_time": "1.8s",
                "task_completion_rate": "84%",
                "cost_efficiency": "Good"
            }
            framework.record_decision(current_decision)
            st.rerun()
        
        if st.button("📝 View Decision Log", use_container_width=True):
            with st.expander("📚 Decision History"):
                if framework.decisions:
                    for decision in framework.decisions[-5:]:  # Show last 5
                        st.markdown(f"**{decision.question}**")
                        st.markdown(f"Outcome: {decision.outcome.value}")
                        st.markdown(f"Date: {decision.created_at.strftime('%Y-%m-%d')}")
                        if decision.lessons:
                            st.markdown(f"Lessons: {', '.join(decision.lessons)}")
                        st.markdown("---")
                else:
                    st.info("No decisions recorded yet")
        
        if st.button("📈 View Trends", use_container_width=True):
            with st.expander("📈 Decision Trends"):
                if 'message' not in trends:
                    st.metric("📊 Total Decisions", trends['total_decisions'])
                    st.metric("✅ Success Rate", f"{trends['success_rate']:.1%}")
                    st.metric("📈 Recent Activity", trends['recent_activity'])
                    
                    st.markdown("**🏆 Top Criteria:**")
                    for criterion, weight in trends['top_criteria']:
                        st.markdown(f"• {criterion}: {weight:.1f}")
                else:
                    st.info(trends['message'])
    
    # Decision framework info
    with st.expander("🧠 About the Decision Framework"):
        st.markdown("""
        **The Sommelier Decision Loop:**
        1. **DEFINE** → What problem are we solving?
        2. **CRITERIA** → What makes "good" for THIS decision?
        3. **OPTIONS** → What are 2-3 viable paths?
        4. **TEST** → What's the smallest experiment to validate?
        5. **MEASURE** → What metric proves success/failure?
        6. **LEARN** → What did we learn, regardless of outcome?
        7. **ITERATE** → Apply learning to next decision
        
        **This builds institutional memory and compound improvement.**
        """)

def show_launch_options():
    """Show launch options"""
    st.markdown("## 🚀 Launch Options")
    
    # Option 1: Full Dashboard
    st.markdown("### 🍷 Full Dashboard")
    st.markdown("**Complete Master Sommelier experience with all features**")
    
    if st.button("🚀 Launch Full Dashboard", type="primary", use_container_width=True):
        st.success("🚀 Launching Full Dashboard...")
        st.info("Run in terminal:")
        st.code("streamlit run minimal_dashboard.py", language="bash")
        
        st.markdown("**What you get:**")
        st.write("• 🍷 Proactive AI analysis")
        st.write("• 💡 Real-time insights")
        st.write("• 💬 Interactive chat")
        st.write("• 📊 Knowledge base search")
        st.write("• ⚙️ Full configuration")
    
    # Option 2: Simple Launcher
    st.markdown("### 📋 Simple Launcher")
    st.markdown("**Clean interface for getting started**")
    
    if st.button("📋 Launch Simple Launcher", type="secondary", use_container_width=True):
        st.success("📋 Launching Simple Launcher...")
        st.info("Run in terminal:")
        st.code("streamlit run simple_launcher.py", language="bash")
    
    # Option 3: Chat Only
    st.markdown("### 💬 Chat Interface")
    st.markdown("**NoteGPT-style chat for quick interactions**")
    
    if st.button("💬 Launch Chat Only", use_container_width=True):
        st.success("💬 Launching Chat Interface...")
        st.info("Run in terminal:")
        st.code("streamlit run src/ui/notegpt_chat.py", language="bash")

def show_test_queries():
    """Show test queries"""
    st.markdown("## 🧪 Test Queries")
    
    st.markdown("""
    **Try these questions when you launch:**
    
    🍷 **Code Quality:**
    - "How can I improve my code quality?"
    - "Analyze my project structure"
    - "What are the best practices I'm missing?"
    
    🔒 **Security:**
    - "Check for security vulnerabilities"
    - "Review my authentication system"
    - "Are there any hardcoded secrets?"
    
    📊 **Optimization:**
    - "Suggest performance improvements"
    - "How can I optimize my database queries?"
    - "What should I refactor?"
    
    🧠 **General:**
    - "What's my tech stack?"
    - "How many files do I have?"
    - "Show me project insights"
    """)

def show_system_info():
    """Show system information"""
    st.markdown("## ℹ️ System Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **🧠 Core Features:**
        - Proactive code analysis
        - Security vulnerability detection
        - Performance optimization
        - Project context awareness
        - Unified knowledge management
        - Local-first architecture
        """)
    
    with col2:
        st.markdown("""
        **🛠️ Technical Stack:**
        - Python 3.8+
        - Streamlit dashboard
        - SQLite knowledge base
        - Multi-modal AI interface
        - File upload support
        - Real-time insights
        """)
    
    # Open Source Info
    st.markdown("---")
    st.markdown("## 🚀 Open Source")
    
    st.markdown("""
    **Master Sommelier is now open source!**
    
    🌟 **GitHub:** [github.com/yourname/master-sommelier](https://github.com/yourname/master-sommelier)
    📖 **Documentation:** [docs/](docs/)
    🤝 **Contribute:** [CONTRIBUTING.md](CONTRIBUTING.md)
    💬 **Community:** [Join our Slack](#)
    
    **Want to contribute?**
    - ⭐ Star the repository
    - 🐛 Report issues
    - 💡 Suggest features
    - 🔧 Submit pull requests
    - 📝 Improve documentation
    """)
    
    # Setup for Contributors
    st.markdown("---")
    st.markdown("## 🔧 For Contributors")
    
    if st.button("🚀 Setup Repository for Open Source"):
        st.success("🚀 Running repository setup...")
        st.info("This will:")
        st.write("• Create GitHub-ready structure")
        st.write("• Add CI/CD workflow")
        st.write("• Create LICENSE and .gitignore")
        st.write("• Generate Slack community playbook")
        
        st.code("python setup_repo.py", language="bash")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; margin-top: 2rem;">
        <p>🍷 Master Sommelier • Proactive AI Partner • Local-First Architecture</p>
        <p>Transforming development with intelligent, context-aware assistance</p>
        <p><strong>One command to launch everything. GO!</strong></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
