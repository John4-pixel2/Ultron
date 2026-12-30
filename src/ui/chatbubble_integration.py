"""
Chatbubble Integration Helper
Einfache Integration für alle Streamlit Seiten
"""

import streamlit as st
from typing import Optional

def add_chatbubble_to_page(page_name: str = "unknown"):
    """
    Fügt Developer Chatbubble zu jeder Streamlit Seite hinzu
    
    Args:
        page_name: Name der Seite für Tracking
    """
    try:
        # Import nur bei Bedarf
        from src.ui.developer_chatbubble import chatbubble
        
        if chatbubble:
            # HTML für Chatbubble rendern
            chatbubble_html = chatbubble.render_chatbubble_html(page_name)
            st.markdown(chatbubble_html, unsafe_allow_html=True)
            
            # Sidebar Feedback Options
            with st.sidebar:
                st.markdown("---")
                st.markdown("### **Feedback**")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Bug", key=f"bug_{page_name}", use_container_width=True):
                        submit_quick_feedback(page_name, "bug", "Bug report")
                with col2:
                    if st.button("Improve", key=f"improve_{page_name}", use_container_width=True):
                        submit_quick_feedback(page_name, "improvement", "Improvement suggestion")
                
                custom_feedback = st.text_area("Feedback:", key=f"feedback_{page_name}", height=100)
                if st.button("Send", key=f"send_{page_name}", use_container_width=True):
                    if custom_feedback.strip():
                        submit_quick_feedback(page_name, "general", custom_feedback)
                        st.success("Thanks for your feedback!")
                        st.rerun()
    
    except Exception as e:
        # Silently fail - Chatbubble ist optional
        pass

def submit_quick_feedback(page_name: str, feedback_type: str, message: str):
    """Sendet Quick Feedback an API"""
    try:
        import requests
        from datetime import datetime
        
        feedback_data = {
            "message": message,
            "page": page_name,
            "feedback_type": feedback_type,
            "user_action": "quick_feedback",
            "timestamp": datetime.now().isoformat()
        }
        
        # Async send ohne Blockierung
        requests.post(
            "http://localhost:8000/api/feedback",
            json=feedback_data,
            timeout=1.0
        )
        
    except Exception:
        # Fail silently - Feedback ist optional
        pass

# CSS für alle Seiten
CHATBUBBLE_CSS = """
<style>
/* Developer Chatbubble Styles - Global */
.developer-chatbubble {
    position: fixed !important;
    bottom: 20px !important;
    right: 20px !important;
    z-index: 10000 !important;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
}

.chatbubble-toggle {
    width: 60px !important;
    height: 60px !important;
    border-radius: 50% !important;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    color: white !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    cursor: pointer !important;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3) !important;
    transition: all 0.3s ease !important;
    font-size: 24px !important;
    font-weight: bold !important;
}

.chatbubble-toggle:hover {
    transform: scale(1.1) !important;
    box-shadow: 0 6px 25px rgba(0,0,0,0.4) !important;
}

/* Streamlit Override Fix */
.stButton > button {
    transition: all 0.2s ease !important;
}

.stButton > button:hover {
    transform: translateY(-1px) !important;
}
</style>
"""

def inject_global_styles():
    """Injiziert globale CSS Styles"""
    st.markdown(CHATBUBBLE_CSS, unsafe_allow_html=True)
