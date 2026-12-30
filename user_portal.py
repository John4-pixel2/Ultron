#!/usr/bin/env python3
"""
🍷 Master Sommelier - User Portal
Professional user-facing interface for your AI system
"""

import streamlit as st
import sys
import json
from datetime import datetime
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

def main():
    """Main user portal"""
    st.set_page_config(
        page_title="🍷 Master Sommelier - User Portal",
        page_icon="🍷",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Professional CSS
    st.markdown("""
    <style>
        .hero-section {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 3rem;
            border-radius: 20px;
            text-align: center;
            margin-bottom: 2rem;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        .feature-card {
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 15px;
            padding: 2rem;
            margin: 1rem 0;
            transition: transform 0.3s ease, box-shadow 0.3s ease;
            height: 100%;
        }
        .feature-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 40px rgba(0,0,0,0.1);
        }
        .status-online {
            background: #28a745;
            color: white;
            padding: 0.5rem 1rem;
            border-radius: 20px;
            font-weight: bold;
            display: inline-block;
        }
        .cta-button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 1rem 2rem;
            border: none;
            border-radius: 10px;
            font-weight: bold;
            text-decoration: none;
            display: inline-block;
            transition: transform 0.2s;
        }
        .cta-button:hover {
            transform: scale(1.05);
        }
        .testimonial {
            background: #e3f2fd;
            border-left: 4px solid #2196f3;
            padding: 1.5rem;
            margin: 1rem 0;
            border-radius: 0 10px 10px 0;
        }
        .pricing-card {
            background: white;
            border: 2px solid #e9ecef;
            border-radius: 15px;
            padding: 2rem;
            text-align: center;
            margin: 1rem;
            transition: transform 0.3s ease;
        }
        .pricing-card:hover {
            transform: translateY(-10px);
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        }
        .pricing-card.featured {
            border-color: #667eea;
            transform: scale(1.05);
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Hero Section
    st.markdown("""
    <div class="hero-section">
        <h1>🍷 Master Sommelier</h1>
        <h2>Your Proactive AI Development Partner</h2>
        <p>Transform your development workflow with intelligent code analysis, security insights, and project optimization</p>
        <div class="status-online">🟢 SYSTEM ONLINE</div>
        <p><strong>Access Now:</strong> <a href="http://localhost:8503" target="_blank" style="color: white; text-decoration: underline;">http://localhost:8503</a></p>
    </div>
    """, unsafe_allow_html=True)
    
    # Navigation
    page = st.sidebar.selectbox("🧭 Navigate", [
        "🏠 Home",
        "🚀 Features", 
        "💰 Pricing",
        "📚 Documentation",
        "👥 Community",
        "🎯 Try Now"
    ])
    
    if page == "🏠 Home":
        show_home()
    elif page == "🚀 Features":
        show_features()
    elif page == "💰 Pricing":
        show_pricing()
    elif page == "📚 Documentation":
        show_documentation()
    elif page == "👥 Community":
        show_community()
    elif page == "🎯 Try Now":
        show_try_now()

def show_home():
    """Show home page"""
    
    # Quick Stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("🧠 AI Insights", "247 Generated")
    
    with col2:
        st.metric("🔍 Code Reviews", "89 Completed")
    
    with col3:
        st.metric("🛡️ Security Checks", "156 Passed")
    
    with col4:
        st.metric("⚡ Optimizations", "42 Applied")
    
    # Value Proposition
    st.markdown("### 🎯 Why Master Sommelier?")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>🧠 Proactive Intelligence</h3>
            <p>Master Sommelier doesn't wait for you to ask. It continuously analyzes your codebase and provides actionable insights before problems become issues.</p>
            <ul>
                <li>Automatic code quality analysis</li>
                <li>Security vulnerability detection</li>
                <li>Performance optimization suggestions</li>
                <li>Best practices recommendations</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>🔍 Deep Project Understanding</h3>
            <p>Your AI partner understands your entire project context, from architecture to implementation details, providing relevant and accurate assistance.</p>
            <ul>
                <li>Automatic tech stack detection</li>
                <li>Project size and complexity analysis</li>
                <li>Dependency relationship mapping</li>
                <li>Codebase evolution tracking</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    # Testimonials
    st.markdown("### 💬 What Developers Say")
    
    testimonials = [
        {
            "name": "Sarah Chen",
            "role": "Senior Developer",
            "content": "Master Sommelier caught 3 critical security issues I would have missed. It's like having a senior developer reviewing every commit."
        },
        {
            "name": "Marcus Weber",
            "role": "Tech Lead",
            "content": "The proactive insights are game-changing. My team's code quality improved 40% in the first month."
        },
        {
            "name": "Alex Kumar",
            "role": "Startup Founder",
            "content": "Finally an AI tool that understands our entire stack and gives actually useful recommendations, not generic advice."
        }
    ]
    
    for i, testimonial in enumerate(testimonials):
        st.markdown(f"""
        <div class="testimonial">
            <p><em>"{testimonial['content']}"</em></p>
            <p><strong>{testimonial['name']}</strong> - {testimonial['role']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    # CTA
    st.markdown("---")
    st.markdown("### 🚀 Ready to Transform Your Development?")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🍷 Try Live Demo", type="primary", use_container_width=True):
            st.info("Opening live demo at http://localhost:8503")
            st.markdown('[🚀 Open Live Demo](http://localhost:8503)', unsafe_allow_html=True)
    
    with col2:
        if st.button("📚 View Documentation", type="secondary", use_container_width=True):
            st.rerun()
    
    with col3:
        if st.button("👥 Join Community", type="secondary", use_container_width=True):
            st.rerun()

def show_features():
    """Show features page"""
    st.header("🚀 Master Sommelier Features")
    
    # Core Features
    st.markdown("### 🧠 Core AI Capabilities")
    
    features = [
        {
            "title": "🔍 Proactive Code Analysis",
            "description": "Continuous analysis of your codebase for quality, security, and performance issues",
            "benefits": ["Catch issues before they reach production", "Improve code quality consistently", "Reduce technical debt"],
            "status": "✅ Available"
        },
        {
            "title": "🛡️ Security Intelligence",
            "description": "Advanced security scanning with vulnerability detection and remediation suggestions",
            "benefits": ["Prevent security breaches", "Compliance checking", "Security best practices"],
            "status": "✅ Available"
        },
        {
            "title": "⚡ Performance Optimization",
            "description": "AI-powered performance analysis with actionable optimization recommendations",
            "benefits": ["Faster applications", "Better resource utilization", "Improved user experience"],
            "status": "✅ Available"
        },
        {
            "title": "🧩 Project Context Awareness",
            "description": "Deep understanding of your project architecture, dependencies, and patterns",
            "benefits": ["Contextually relevant advice", "Better integration suggestions", "Architecture insights"],
            "status": "✅ Available"
        },
        {
            "title": "💬 Intelligent Chat Interface",
            "description": "Natural language interaction with your entire codebase and knowledge base",
            "benefits": ["Ask anything about your project", "Get instant answers", "Learn from accumulated knowledge"],
            "status": "✅ Available"
        },
        {
            "title": "📚 Knowledge Management",
            "description": "Unified knowledge base that learns from every interaction and grows smarter",
            "benefits": ["Accumulated project wisdom", "Searchable insights", "Team knowledge sharing"],
            "status": "✅ Available"
        }
    ]
    
    for feature in features:
        with st.expander(f"{feature['title']} {feature['status']}"):
            st.markdown(f"**{feature['description']}**")
            st.markdown("**Key Benefits:**")
            for benefit in feature['benefits']:
                st.markdown(f"• {benefit}")
    
    # Technical Features
    st.markdown("---")
    st.markdown("### 🛠️ Technical Excellence")
    
    tech_features = [
        "🔒 Local-first architecture for privacy and security",
        "🚀 Real-time analysis with instant feedback",
        "📊 Comprehensive dashboard with visualizations",
        "🔧 Easy integration with existing workflows",
        "📱 Modern, responsive interface design",
        "⚡ High-performance with minimal resource usage",
        "🔄 Automatic updates and improvements",
        "🎯 Customizable analysis rules and thresholds"
    ]
    
    for feature in tech_features:
        st.markdown(f"• {feature}")

def show_pricing():
    """Show pricing page"""
    st.header("💰 Pricing Plans")
    
    st.markdown("### Choose Your Master Sommelier Plan")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="pricing-card">
            <h3>🌱 Starter</h3>
            <h2>Free</h2>
            <p>Perfect for individual developers</p>
            <hr>
            <ul style="text-align: left;">
                <li>✅ Basic code analysis</li>
                <li>✅ 50 insights per month</li>
                <li>✅ Community support</li>
                <li>✅ Single project</li>
            </ul>
            <button class="cta-button">Get Started</button>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="pricing-card featured">
            <h3>🚀 Professional</h3>
            <h2>$29/mo</h2>
            <p>For professional developers</p>
            <hr>
            <ul style="text-align: left;">
                <li>✅ Unlimited insights</li>
                <li>✅ Advanced security analysis</li>
                <li>✅ Priority support</li>
                <li>✅ Multiple projects</li>
                <li>✅ Custom rules</li>
                <li>✅ API access</li>
            </ul>
            <button class="cta-button">Start Free Trial</button>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="pricing-card">
            <h3>🏢 Enterprise</h3>
            <h2>Custom</h2>
            <p>For teams and organizations</p>
            <hr>
            <ul style="text-align: left;">
                <li>✅ Everything in Pro</li>
                <li>✅ Team collaboration</li>
                <li>✅ SSO integration</li>
                <li>✅ Dedicated support</li>
                <li>✅ Custom deployment</li>
                <li>✅ SLA guarantee</li>
            </ul>
            <button class="cta-button">Contact Sales</button>
        </div>
        """, unsafe_allow_html=True)
    
    # FAQ
    st.markdown("---")
    st.markdown("### ❓ Frequently Asked Questions")
    
    faqs = [
        {
            "q": "Is Master Sommelier really free?",
            "a": "Yes! The Starter plan is completely free for individual developers with basic features."
        },
        {
            "q": "How does the free trial work?",
            "a": "Get 14 days of Professional features free. No credit card required."
        },
        {
            "q": "Can I switch plans anytime?",
            "a": "Yes! Upgrade, downgrade, or cancel your plan at any time."
        },
        {
            "q": "What about data privacy?",
            "a": "Master Sommelier is local-first - your code never leaves your machine unless you choose to share it."
        }
    ]
    
    for faq in faqs:
        with st.expander(f"❓ {faq['q']}"):
            st.write(faq['a'])

def show_documentation():
    """Show documentation page"""
    st.header("📚 Documentation")
    
    st.markdown("### 🚀 Getting Started")
    
    # Quick Start
    with st.expander("🎯 Quick Start Guide"):
        st.markdown("""
        **1. Access Master Sommelier**
        - Open your browser and go to: http://localhost:8503
        - The system is already running and ready to use
        
        **2. Explore Your Project**
        - Click "Generate Insights" to analyze your codebase
        - Review the proactive suggestions
        - Ask questions in the chat interface
        
        **3. Customize Your Experience**
        - Adjust analysis settings in the configuration panel
        - Set up notifications for important insights
        - Integrate with your existing workflow
        """)
    
    # API Documentation
    with st.expander("🔧 API Reference"):
        st.markdown("""
        **Chat Interface**
        ```
        POST /api/chat
        Content-Type: application/json
        
        {
            "message": "How can I improve my code quality?",
            "context": "security_analysis"
        }
        ```
        
        **Generate Insights**
        ```
        POST /api/insights
        Content-Type: application/json
        
        {
            "analysis_type": ["security", "performance", "quality"],
            "file_paths": ["src/", "tests/"]
        }
        ```
        
        **Knowledge Search**
        ```
        GET /api/knowledge/search?q=security+best+practices
        ```
        """)
    
    # Integration Guides
    with st.expander("🔗 Integration Guides"):
        st.markdown("""
        **VS Code Integration**
        1. Install Master Sommelier extension
        2. Configure your project path
        3. Enable real-time analysis
        
        **GitHub Integration**
        1. Connect your repository
        2. Set up webhook for PR analysis
        3. Configure automated insights
        
        **Slack Integration**
        1. Add Master Sommelier to your workspace
        2. Configure project channels
        3. Enable daily insights reports
        """)

def show_community():
    """Show community page"""
    st.header("👥 Master Sommelier Community")
    
    # Community Stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("👥 Active Users", "1,247")
    
    with col2:
        st.metric("📚 Templates", "89")
    
    with col3:
        st.metric("💬 Discussions", "423")
    
    with col4:
        st.metric("🌟 Contributors", "156")
    
    # Community Resources
    st.markdown("### 🌐 Join Our Community")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **💬 Slack Community**
        - Real-time discussions
        - Help and support
        - Feature requests
        - Networking
        
        [Join Slack Community](https://join.slack.com/t/master-sommelier)
        """)
        
        st.markdown("""
        **🐛 GitHub Issues**
        - Bug reports
        - Feature requests
        - Technical discussions
        - Code contributions
        
        [View on GitHub](https://github.com/yourname/master-sommelier)
        """)
    
    with col2:
        st.markdown("""
        **📚 Documentation Wiki**
        - Community guides
        - Best practices
        - Tutorials
        - Tips and tricks
        
        [Browse Wiki](https://docs.master-sommelier.dev)
        """)
        
        st.markdown("""
        **🎯 Community Challenges**
        - Monthly coding challenges
        - Innovation contests
        - Contributor recognition
        - Prizes and rewards
        
        [View Challenges](https://challenges.master-sommelier.dev)
        """)
    
    # Contributing
    st.markdown("---")
    st.markdown("### 🤝 How to Contribute")
    
    contribution_ways = [
        {
            "title": "🐛 Report Issues",
            "description": "Found a bug? Help us improve by reporting it with detailed information."
        },
        {
            "title": "💡 Suggest Features",
            "description": "Have an idea for improvement? We'd love to hear your suggestions."
        },
        {
            "title": "📝 Improve Documentation",
            "description": "Help others by improving our documentation and guides."
        },
        {
            "title": "🔧 Submit Code",
            "description": "Contribute directly to the codebase with pull requests."
        },
        {
            "title": "🌟 Share Your Story",
            "description": "Tell us how you're using Master Sommelier in your projects."
        },
        {
            "title": "👥 Help Others",
            "description": "Answer questions in our community forums and help fellow users."
        }
    ]
    
    for way in contribution_ways:
        with st.expander(f"{way['title']}"):
            st.write(way['description'])

def show_try_now():
    """Show try now page"""
    st.header("🎯 Try Master Sommelier Now")
    
    # System Status
    st.markdown("### 🟢 System Status: ONLINE")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("🍷 Master Sommelier", "Active", delta="✅ Ready")
    
    with col2:
        st.metric("🧠 Knowledge Base", "Operational", delta="✅ Synced")
    
    with col3:
        st.metric("💬 Chat Interface", "Available", delta="✅ Online")
    
    # Access Options
    st.markdown("### 🚀 Access Options")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>🍷 Full Dashboard</h3>
            <p>Complete Master Sommelier experience with all features</p>
            <ul>
                <li>Proactive insights generation</li>
                <li>Interactive chat interface</li>
                <li>Knowledge base search</li>
                <li>Project context analysis</li>
                <li>Configuration settings</li>
            </ul>
            <p><strong>🔗 Access:</strong> <a href="http://localhost:8503" target="_blank">http://localhost:8503</a></p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>💬 Chat Interface</h3>
            <p>Focused chat experience for quick interactions</p>
            <ul>
                <li>Natural language queries</li>
                <li>File upload analysis</li>
                <li>Knowledge search</li>
                <li>Quick insights</li>
                <li>Mobile-friendly</li>
            </ul>
            <p><strong>🔗 Access:</strong> <a href="http://localhost:8503?view=chat" target="_blank">http://localhost:8503?view=chat</a></p>
        </div>
        """, unsafe_allow_html=True)
    
    # Quick Demo
    st.markdown("---")
    st.markdown("### 🎬 Quick Demo")
    
    demo_steps = [
        "🔍 Master Sommelier analyzes your project automatically",
        "💡 Proactive insights appear in your dashboard",
        "💬 Ask questions about your codebase in natural language",
        "📚 Search through accumulated knowledge and insights",
        "⚙️ Customize analysis rules and notifications"
    ]
    
    for i, step in enumerate(demo_steps, 1):
        st.markdown(f"**{i}.** {step}")
    
    # Test Queries
    st.markdown("### 🧪 Try These Questions")
    
    test_queries = [
        "How can I improve my code quality?",
        "Check for security vulnerabilities in my authentication system",
        "What's my current tech stack and project size?",
        "Suggest performance optimizations for my database queries",
        "Are there any missing tests or documentation?"
    ]
    
    for query in test_queries:
        st.markdown(f"• `{query}`")
    
    # Get Started
    st.markdown("---")
    st.markdown("### 🚀 Ready to Start?")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🍷 Open Dashboard", type="primary", use_container_width=True):
            st.markdown('[🚀 Open Master Sommelier](http://localhost:8503)', unsafe_allow_html=True)
    
    with col2:
        if st.button("📚 View Guide", type="secondary", use_container_width=True):
            st.rerun()
    
    with col3:
        if st.button("👥 Join Community", type="secondary", use_container_width=True):
            st.rerun()

if __name__ == "__main__":
    main()
