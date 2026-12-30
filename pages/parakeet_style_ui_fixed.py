"""
Parakeet-Style Modern UI for Master Sommelier
Phase 1: UX Polish - Enhanced Streamlit Interface
"""

import hashlib
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import streamlit as st
import requests

# Import Developer Chatbubble
try:
    from src.ui.developer_chatbubble import chatbubble
except ImportError:
    chatbubble = None

# Page config for modern look
st.set_page_config(
    page_title="Master Sommelier AI",
    page_icon="🍷",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Translations dictionary
TRANSLATIONS = {
    "en": {
        "title": "Master Sommelier",
        "subtitle": "AI Operating System",
        "select_agent": "Select Agent",
        "settings": "Settings",
        "language": "Language",
        "auto_suggestions": "Auto-suggestions",
        "typing_animation": "Typing animation",
        "message_placeholder": "Ask {agent} anything...",
        "send": "Send",
        "suggested_tasks": "Suggested Tasks",
        "agent_stats": "Agent Stats",
        "tasks_completed": "Tasks Completed",
        "success_rate": "Success Rate",
        "skills": "Skills",
        "online": "Online",
        "hello_message": "👋 Hello! I'm {agent}. How can I help you today?",
        "responses": {
            "Sommelier": "🍷 Let me coordinate the best approach for this. I'll analyze the system and suggest optimal strategies.",
            "Architect": "💻 I'll design a technical solution for this. Let me research the best patterns and APIs.",
            "Writer": "✍️ I'll help craft the perfect message or documentation for this.",
            "Analyst": "🔬 Let me gather data and analyze this thoroughly before providing insights.",
            "Auditor": "🧐 I'll review this for quality, security, and best practices.",
        },
        "agent_descriptions": {
            "Sommelier": "Your main AI secretary. Expert on system health, strategy, and agent coordination.",
            "Architect": "Designs technical solutions, researches APIs, and proposes implementation plans.",
            "Writer": "Helps with creative writing, emails, documentation, and communication.",
            "Analyst": "Gathers and analyzes data, facts, and external information.",
            "Auditor": "Performs static code analysis, identifies quality and security issues.",
        },
        "suggestions": {
            "Sommelier": [
                "Analyze system health",
                "Coordinate multi-agent task",
                "Review strategic goals",
                "Optimize workflow",
            ],
            "Architect": [
                "Design API endpoint",
                "Research integration pattern",
                "Review code architecture",
                "Propose technical solution",
            ],
            "Writer": [
                "Draft documentation",
                "Write email template",
                "Create blog post",
                "Edit existing content",
            ],
            "Analyst": [
                "Research market data",
                "Analyze trends",
                "Gather external insights",
                "Compare solutions",
            ],
            "Auditor": [
                "Security audit",
                "Code review",
                "Quality check",
                "Compliance review",
            ],
        },
    },
    "de": {
        "title": "Master Sommelier",
        "subtitle": "KI-Betriebssystem",
        "select_agent": "Agent auswählen",
        "settings": "Einstellungen",
        "language": "Sprache",
        "auto_suggestions": "Auto-Vorschläge",
        "typing_animation": "Tipp-Animation",
        "message_placeholder": "Frage {agent} etwas...",
        "send": "Senden",
        "suggested_tasks": "Vorgeschlagene Aufgaben",
        "agent_stats": "Agent-Statistik",
        "tasks_completed": "Abgeschlossene Aufgaben",
        "success_rate": "Erfolgsrate",
        "skills": "Fähigkeiten",
        "online": "Online",
        "hello_message": "👋 Hallo! Ich bin {agent}. Wie kann ich dir helfen?",
        "responses": {
            "Sommelier": "🍷 Lass mich den besten Ansatz koordinieren. Ich analysiere das System und schlage optimale Strategien vor.",
            "Architect": "💻 Ich entwerfe eine technische Lösung dafür. Lass mich die besten Patterns und APIs recherchieren.",
            "Writer": "✍️ Ich helfe dir, die perfekte Nachricht oder Dokumentation zu verfassen.",
            "Analyst": "🔬 Lass mich Daten sammeln und gründlich analysieren, bevor ich Erkenntnisse liefere.",
            "Auditor": "🧐 Ich überprüfe das auf Qualität, Sicherheit und Best Practices.",
        },
        "agent_descriptions": {
            "Sommelier": "Dein Haupt-KI-Sekretär. Experte für System-Health, Strategie und Agent-Koordination.",
            "Architect": "Designt technische Lösungen, recherchiert APIs und schlägt Implementierungspläne vor.",
            "Writer": "Hilft beim kreativen Schreiben, E-Mails, Dokumentation und Kommunikation.",
            "Analyst": "Sammelt und analysiert Daten, Fakten und externe Informationen.",
            "Auditor": "Führt statische Code-Analyse durch, identifiziert Qualitäts- und Sicherheitsprobleme.",
        },
        "suggestions": {
            "Sommelier": [
                "System-Health analysieren",
                "Multi-Agent-Aufgabe koordinieren",
                "Strategische Ziele prüfen",
                "Workflow optimieren",
            ],
            "Architect": [
                "API-Endpunkt designen",
                "Integrations-Pattern recherchieren",
                "Code-Architektur reviewen",
                "Technische Lösung vorschlagen",
            ],
            "Writer": [
                "Dokumentation entwerfen",
                "E-Mail-Vorlage schreiben",
                "Blog-Post erstellen",
                "Inhalt editieren",
            ],
            "Analyst": [
                "Marktdaten recherchieren",
                "Trends analysieren",
                "Externe Erkenntnisse sammeln",
                "Lösungen vergleichen",
            ],
            "Auditor": [
                "Sicherheits-Audit",
                "Code-Review",
                "Qualitäts-Check",
                "Compliance-Prüfung",
            ],
        },
    },
}


def get_text(key: str, lang: str = "en", **kwargs) -> str:
    """Get translated text"""
    translation = TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get(key, key)
    if isinstance(translation, dict):
        return translation
    return translation.format(**kwargs) if kwargs else translation


# Custom CSS for Parakeet-style UI
st.markdown(
    """
<style>
    /* Modern color scheme */
    :root {
        --primary: #7B2D8E;
        --secondary: #9C4FB4;
        --accent: #00D9C0;
        --bg-dark: #1a1a2e;
        --bg-card: #16213e;
        --text-light: #eee;
    }

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
        border-right: 1px solid rgba(255,255,255,0.1);
    }

    /* Agent cards */
    .agent-card {
        background: linear-gradient(135deg, #16213e 0%, #0f3460 100%);
        border-radius: 12px;
        padding: 16px;
        margin: 8px 0;
        border: 1px solid rgba(123, 45, 142, 0.3);
        transition: all 0.3s ease;
        cursor: pointer;
    }

    .agent-card:hover {
        transform: translateX(5px);
        border-color: #00D9C0;
        box-shadow: 0 4px 20px rgba(0, 217, 192, 0.2);
    }

    .agent-card.active {
        border-color: #00D9C0;
        background: linear-gradient(135deg, #0f3460 0%, #16213e 100%);
    }

    /* Chat bubbles */
    .chat-message {
        padding: 12px 16px;
        border-radius: 18px;
        margin: 8px 0;
        max-width: 80%;
        animation: fadeIn 0.3s ease;
    }

    .chat-message.user {
        background: linear-gradient(135deg, #7B2D8E 0%, #9C4FB4 100%);
        color: white;
        margin-left: auto;
        border-bottom-right-radius: 4px;
    }

    .chat-message.assistant {
        background: linear-gradient(135deg, #16213e 0%, #0f3460 100%);
        color: #eee;
        border: 1px solid rgba(255,255,255,0.1);
        border-bottom-left-radius: 4px;
    }

    /* Typing indicator */
    .typing-indicator {
        display: flex;
        gap: 4px;
        padding: 12px 16px;
        background: #16213e;
        border-radius: 18px;
        width: fit-content;
        border-bottom-left-radius: 4px;
    }

    .typing-dot {
        width: 8px;
        height: 8px;
        background: #00D9C0;
        border-radius: 50%;
        animation: typing 1.4s infinite;
    }

    .typing-dot:nth-child(2) { animation-delay: 0.2s; }
    .typing-dot:nth-child(3) { animation-delay: 0.4s; }

    @keyframes typing {
        0%, 60%, 100% { transform: translateY(0); }
        30% { transform: translateY(-10px); }
    }

    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }

    /* Skill badges */
    .skill-badge {
        display: inline-block;
        background: rgba(0, 217, 192, 0.2);
        color: #00D9C0;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.75rem;
        margin: 2px;
        border: 1px solid rgba(0, 217, 192, 0.3);
    }

    /* Input area */
    .stTextInput > div > div > input {
        background: #16213e;
        border: 1px solid rgba(255,255,255,0.2);
        border-radius: 24px;
        color: white;
        padding: 12px 20px;
    }

    /* Header */
    .main-header {
        background: linear-gradient(135deg, #7B2D8E 0%, #9C4FB4 100%);
        padding: 24px;
        border-radius: 16px;
        margin-bottom: 24px;
    }

    /* Status indicators */
    .status-online {
        display: inline-block;
        width: 8px;
        height: 8px;
        background: #00D9C0;
        border-radius: 50%;
        margin-right: 8px;
        animation: pulse 2s infinite;
    }

    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
</style>
""",
    unsafe_allow_html=True,
)


class ParakeetStyleUI:
    """Modern UI component for Master Sommelier"""

    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.agents = self._load_agents()
        # Initialize session state for language if not exists
        if "language" not in st.session_state:
            st.session_state["language"] = "de"  # Default to German
        self.current_agent = st.session_state.get("current_agent", "Sommelier")
        self.lang = st.session_state.get("language", "de")

    def _load_agents(self) -> List[Dict[str, Any]]:
        """Load agent configuration"""
        config_path = self.project_root / "config" / "agents.json"
        if config_path.exists():
            with open(config_path, "r") as f:
                return json.load(f)
        return []

    def render_sidebar(self):
        """Render Parakeet-style agent selector sidebar with System Overview"""
        st.sidebar.markdown(
            """
        <div style="text-align: center; padding: 20px 0;">
            <h1 style="color: #7B2D8E; margin: 0;">🍷</h1>
            <h3 style="color: #eee; margin: 8px 0;">Master Sommelier</h3>
            <p style="color: #888; font-size: 0.8rem;">AI Operating System</p>
        </div>
        """,
            unsafe_allow_html=True,
        )

        st.sidebar.markdown("---")
        
        # System Overview Section
        st.sidebar.markdown(
            """
        <p style="color: #888; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 12px;">
            🎯 System Overview
        </p>
        """,
            unsafe_allow_html=True,
        )
        
        # Available Systems
        systems = [
            {"name": "AI Production Dashboard", "port": 8501, "icon": "📊", "active": True},
            {"name": "Orchestrator Chat", "port": 8502, "icon": "🤖", "active": True},
            {"name": "Hall of Agents", "port": 8503, "icon": "👥", "active": True},
            {"name": "Analytics", "port": 8504, "icon": "📈", "active": True},
            {"name": "Agentic Lab", "port": 8505, "icon": "🧪", "active": True},
        ]
        
        for system in systems:
            status = "🟢" if system["active"] else "🔴"
            st.sidebar.markdown(
                f"""
            <div style="background: #1a1a2e; border-radius: 8px; padding: 10px; margin-bottom: 8px; border-left: 3px solid #00D9C0;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="color: #eee; font-size: 0.85rem;">{system['icon']} {system['name']}</span>
                    <span style="font-size: 0.7rem;">{status}</span>
                </div>
                <div style="color: #888; font-size: 0.75rem; margin-top: 4px;">
                    Port {system['port']} {'• Active' if system['active'] else '• Inactive'}
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )
        
        # Quick Launch Section
        st.sidebar.markdown("---")
        st.sidebar.markdown(
            """
        <p style="color: #888; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 12px;">
            🚀 Quick Launch
        </p>
        """,
            unsafe_allow_html=True,
        )
        
        launch_urls = [
            ("🌐 Main Dashboard", "http://localhost:8501"),
            ("🌐 Orchestrator", "http://localhost:8502"),
            ("🌐 Hall of Agents", "http://localhost:8503"),
            ("🌐 Analytics", "http://localhost:8504"),
            ("🌐 Agentic Lab", "http://localhost:8505"),
        ]
        
        for name, url in launch_urls:
            if st.sidebar.button(name, key=f"launch_{name.split()[-1].lower()}", use_container_width=True):
                st.sidebar.info(f"🚀 Opening {name.replace('🌐 ', '')}...")
                # In production, this would open browser
                st.session_state[f"launch_url"] = url
        
        st.sidebar.markdown("---")

        # Agent selector header
        st.sidebar.markdown(
            """
        <p style="color: #888; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px;">
            Select Agent
        </p>
        """,
            unsafe_allow_html=True,
        )

        # Render agent cards
        for agent in self.agents:
            is_active = agent["name"] == self.current_agent

            # Get agent emoji
            emoji_map = {
                "Sommelier": "🍷",
                "Architect": "💻",
                "Writer": "✍️",
                "Analyst": "🔬",
                "Auditor": "🧐",
            }
            emoji = emoji_map.get(agent["name"], "🤖")

            card_class = "agent-card active" if is_active else "agent-card"

            if st.sidebar.button(
                f"{emoji} {agent['name']}",
                key=f"agent_{agent['name']}",
                use_container_width=True,
            ):
                st.session_state["current_agent"] = agent["name"]
                st.rerun()

            # Show agent details in card with translated description
            description = get_text("agent_descriptions", self.lang).get(
                agent["name"], agent.get("description", "AI Agent")
            )
            st.sidebar.markdown(
                f"""
            <div class="{card_class}">
                <div style="display: flex; align-items: center; gap: 12px;">
                    <span style="font-size: 1.5rem;">{emoji}</span>
                    <div>
                        <div style="font-weight: 600; color: #eee;">{agent['name']}</div>
                        <div style="font-size: 0.75rem; color: #888;">
                            {description[:50]}...
                        </div>
                    </div>
                </div>
                <div style="margin-top: 8px;">
                    <span class="status-online"></span>
                    <span style="font-size: 0.7rem; color: #00D9C0;">{get_text('online', self.lang)}</span>
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )

        st.sidebar.markdown("---")

        # Settings section
        with st.sidebar.expander(f"⚙️ {get_text('settings', self.lang)}"):
            selected_lang = st.selectbox(
                get_text("language", self.lang),
                ["English", "Deutsch"],
                index=1 if self.lang == "de" else 0,
                key="language_select",
            )
            # Update language when changed
            new_lang = "de" if selected_lang == "Deutsch" else "en"
            if new_lang != self.lang:
                st.session_state["language"] = new_lang
                st.rerun()

            st.toggle(
                get_text("auto_suggestions", self.lang),
                value=True,
                key="auto_suggestions",
            )
            st.toggle(
                get_text("typing_animation", self.lang),
                value=True,
                key="typing_animation",
            )

    def render_header(self):
        """Render main header"""
        agent = next((a for a in self.agents if a["name"] == self.current_agent), None)

        if agent:
            emoji_map = {
                "Sommelier": "🍷",
                "Architect": "💻",
                "Writer": "✍️",
                "Analyst": "🔬",
                "Auditor": "🧐",
            }
            emoji = emoji_map.get(agent["name"], "🤖")

            # Get translated description
            description = get_text("agent_descriptions", self.lang).get(
                agent["name"], agent.get("description", "")
            )

            st.markdown(
                f"""
            <div class="main-header">
                <div style="display: flex; align-items: center; gap: 16px;">
                    <span style="font-size: 3rem;">{emoji}</span>
                    <div>
                        <h2 style="color: white; margin: 0;">{agent.get('title', agent['name'])}</h2>
                        <p style="color: rgba(255,255,255,0.8); margin: 4px 0 0 0;">
                            {description}
                        </p>
                    </div>
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )

    def render_chat_interface(self):
        """Render chat interface with bubbles"""
        # Check if language changed and update welcome message
        current_lang = self.lang
        if "chat_language" not in st.session_state:
            st.session_state["chat_language"] = current_lang

        lang_changed = st.session_state["chat_language"] != current_lang

        # Initialize or reset chat history if language changed
        if "messages" not in st.session_state or lang_changed:
            st.session_state.messages = [
                {
                    "role": "assistant",
                    "content": get_text(
                        "hello_message", self.lang, agent=self.current_agent
                    ),
                    "timestamp": datetime.now().isoformat(),
                }
            ]
            st.session_state["chat_language"] = current_lang

        # Display chat messages
        for message in st.session_state.messages:
            self._render_message(message)

        # Typing indicator (if thinking)
        if st.session_state.get("is_typing", False):
            self._render_typing_indicator()

        # Input area
        col1, col2 = st.columns([5, 1])

        with col1:
            prompt = st.text_input(
                "Message",
                placeholder=get_text(
                    "message_placeholder", self.lang, agent=self.current_agent
                ),
                label_visibility="collapsed",
                key="chat_input",
            )

        with col2:
            send_button = st.button(
                get_text("send", self.lang), use_container_width=True, type="primary"
            )

        if send_button and prompt:
            self._handle_user_message(prompt)

    def _render_message(self, message: Dict[str, Any]):
        """Render a single chat message"""
        role = message.get("role", "assistant")
        content = message.get("content", "")

        st.markdown(
            f"""
        <div class="chat-message {role}">
            {content}
        </div>
        """,
            unsafe_allow_html=True,
        )

    def _render_typing_indicator(self):
        """Render typing animation"""
        st.markdown(
            """
        <div class="typing-indicator">
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
        </div>
        """,
            unsafe_allow_html=True,
        )

    def _handle_user_message(self, prompt: str):
        """Handle user message with optimistic UI feedback"""
        # Add user message immediately
        st.session_state.messages.append(
            {"role": "user", "content": prompt, "timestamp": datetime.now().isoformat()}
        )

        # Show typing indicator immediately (optimistic feedback)
        st.session_state["is_typing"] = True
        st.session_state["thinking_start"] = time.time()
        st.rerun()

    def _generate_response_with_feedback(self, prompt: str) -> str:
        """Generate response with instant feedback"""
        # Use thread pool for non-blocking generation
        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(
                _generate_response_async, prompt, self.current_agent, self.lang
            )
            # Small delay for UX (simulates thinking but not blocking)
            time.sleep(0.3)
            return future.result()

    def render_suggestions(self):
        """Render task suggestions based on current agent and language"""
        suggestions = get_text("suggestions", self.lang)
        agent_suggestions = suggestions.get(self.current_agent, [])

        st.markdown(
            f"""
        <p style="color: #888; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px; margin-top: 24px;">
            {get_text('suggested_tasks', self.lang)}
        </p>
        """,
            unsafe_allow_html=True,
        )

        cols = st.columns(2)
        for i, suggestion in enumerate(agent_suggestions):
            with cols[i % 2]:
                if st.button(
                    f"⚡ {suggestion}", key=f"suggest_{i}", use_container_width=True
                ):
                    self._handle_user_message(suggestion)

    def render(self):
        """Main render method"""
        self.render_sidebar()
        
        # Add Developer Chatbubble
        self.render_developer_chatbubble()

        # Main content area
        col1, col2 = st.columns([3, 1])

        with col1:
            self.render_header()
            self.render_chat_interface()

        with col2:
            # Agent stats and suggestions - translated
            st.markdown(
                f"""
            <div style="background: #16213e; border-radius: 12px; padding: 16px; margin-bottom: 16px;">
                <h4 style="color: #eee; margin: 0 0 12px 0;">{get_text('agent_stats', self.lang)}</h4>
                <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                    <span style="color: #888; font-size: 0.85rem;">{get_text('tasks_completed', self.lang)}</span>
                    <span style="color: #00D9C0; font-weight: 600;">156</span>
                </div>
                <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                    <span style="color: #888; font-size: 0.85rem;">{get_text('success_rate', self.lang)}</span>
                    <span style="color: #00D9C0; font-weight: 600;">94.5%</span>
                </div>
                <div style="display: flex; justify-content: space-between;">
                    <span style="color: #888; font-size: 0.85rem;">{get_text('skills', self.lang)}</span>
                    <span style="color: #00D9C0; font-weight: 600;">12</span>
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )

            self.render_suggestions()
    
    def render_developer_chatbubble(self):
        """Render Developer Chatbubble component"""
        if chatbubble:
            current_page = "parakeet_ui"
            chatbubble_html = chatbubble.render_chatbubble_html(current_page)
            st.markdown(chatbubble_html, unsafe_allow_html=True)
            
            # Add feedback collection in sidebar
            with st.sidebar:
                st.markdown("---")
                st.markdown("### **Developer Feedback**")
                
                # Quick feedback buttons
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Bug Report", key="bug_btn", use_container_width=True):
                        self._submit_quick_feedback("bug", "Bug report from user")
                with col2:
                    if st.button("Improvement", key="improve_btn", use_container_width=True):
                        self._submit_quick_feedback("improvement", "Improvement suggestion")
                
                # Custom feedback
                custom_feedback = st.text_area("Detailed feedback:", key="custom_feedback")
                if st.button("Send Feedback", key="send_feedback", use_container_width=True):
                    if custom_feedback.strip():
                        self._submit_quick_feedback("general", custom_feedback)
                        st.success("Feedback sent! Thank you!")
                        st.rerun()
    
    def _submit_quick_feedback(self, feedback_type: str, message: str):
        """Submit quick feedback to the system"""
        try:
            feedback_data = {
                "message": message,
                "page": "parakeet_ui",
                "feedback_type": feedback_type,
                "user_action": "quick_feedback",
                "timestamp": datetime.now().isoformat()
            }
            
            # Try to send to API (if running)
            response = requests.post(
                "http://localhost:8000/api/feedback",
                json=feedback_data,
                timeout=2.0
            )
            
            # Also store locally as backup
            if chatbubble:
                from src.ui.developer_chatbubble import FeedbackType
                chatbubble.capture_feedback(
                    feedback_type=FeedbackType(feedback_type) if feedback_type != "general" else FeedbackType.QUESTION,
                    message=message,
                    page="parakeet_ui",
                    user_action="quick_feedback"
                )
            
        except Exception:
            # Silently fail - feedback is optional
            pass


@st.cache_data(ttl=300, show_spinner=False)
def _cached_generate_response(prompt_hash: str, agent: str, lang: str) -> str:
    """Cached response generation - avoids recomputing same queries"""
    responses = TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get("responses", {})
    return responses.get(agent, "I'm processing your request...")


def _generate_response_async(prompt: str, agent: str, lang: str) -> str:
    """Generate response in background thread"""
    # Create hash for caching
    prompt_hash = hashlib.md5(f"{prompt}:{agent}:{lang}".encode()).hexdigest()
    return _cached_generate_response(prompt_hash, agent, lang)


def main():
    """Main entry point with optimized response handling"""
    ui = ParakeetStyleUI()

    # Check if we were typing and need to generate response
    if st.session_state.get("is_typing", False):
        # Calculate thinking time for UX feedback
        thinking_time = time.time() - st.session_state.get(
            "thinking_start", time.time()
        )

        # Ensure minimum visible thinking time (0.5s for UX) but not blocking
        if thinking_time < 0.5:
            time.sleep(0.5 - thinking_time)

        # Get last user message
        last_message = (
            st.session_state.messages[-1] if st.session_state.messages else None
        )
        if last_message and last_message["role"] == "user":
            # Generate with caching (fast!)
            response = ui._generate_response_with_feedback(last_message["content"])

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": response,
                    "timestamp": datetime.now().isoformat(),
                }
            )

        st.session_state["is_typing"] = False
        st.rerun()

    ui.render()


if __name__ == "__main__":
    main()
