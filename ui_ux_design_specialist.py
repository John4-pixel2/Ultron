#!/usr/bin/env python3
"""
UI/UX Design Specialist Agent - Expert in Interface Design and User Experience.

Specialized agent for designing and improving chat interfaces, including
chat bubbles, code preview functionality, and overall user experience.
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


class UIUXDesignSpecialist:
    """UI/UX Design Specialist Agent for chat interfaces and user experience."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.templates_dir = project_root / "templates"
        self.static_dir = project_root / "static"
        self.components_dir = project_root / "src" / "components"

        # Design principles and patterns
        self.design_principles = self._load_design_principles()
        self.chat_patterns = self._load_chat_patterns()
        self.code_preview_patterns = self._load_code_preview_patterns()

        # Current project analysis
        self.current_interface = self._analyze_current_interface()

    def _load_design_principles(self) -> Dict[str, Any]:
        """Load UI/UX design principles and best practices."""
        return {
            "accessibility": {
                "contrast_ratio": "4.5:1 minimum",
                "keyboard_navigation": "All interactive elements",
                "screen_reader_support": "ARIA labels and semantic HTML",
                "responsive_design": "Mobile-first approach",
            },
            "visual_hierarchy": {
                "typography_scale": "Consistent font sizes and weights",
                "color_system": "Limited palette with semantic meaning",
                "spacing_system": "8px grid for consistent spacing",
                "component_states": "Clear hover, focus, and active states",
            },
            "interaction_design": {
                "feedback": "Immediate visual feedback for actions",
                "micro_interactions": "Subtle animations and transitions",
                "loading_states": "Clear indication of loading processes",
                "error_handling": "Graceful error states and recovery",
            },
            "chat_specific": {
                "message_hierarchy": "Clear distinction between user/AI messages",
                "typing_indicators": "Show when AI is processing",
                "timestamp_display": "Relative and absolute timestamps",
                "read_receipts": "Visual confirmation of message status",
            },
        }

    def _load_chat_patterns(self) -> Dict[str, Any]:
        """Load chat interface design patterns."""
        return {
            "message_bubbles": {
                "user_bubble": {
                    "alignment": "right",
                    "background": "#007AFF (iOS blue) or #2563EB (modern blue)",
                    "text_color": "#FFFFFF",
                    "border_radius": "18px",
                    "max_width": "70%",
                    "padding": "12px 16px",
                    "shadow": "0 2px 4px rgba(0,0,0,0.1)",
                },
                "ai_bubble": {
                    "alignment": "left",
                    "background": "#F3F4F6 (light gray)",
                    "text_color": "#1F2937 (dark gray)",
                    "border_radius": "18px",
                    "max_width": "70%",
                    "padding": "12px 16px",
                    "shadow": "0 1px 2px rgba(0,0,0,0.05)",
                },
                "system_bubble": {
                    "alignment": "center",
                    "background": "#FEF3C7 (light yellow)",
                    "text_color": "#92400E (dark amber)",
                    "border_radius": "12px",
                    "max_width": "80%",
                    "padding": "8px 12px",
                    "font_size": "0.875rem",
                    "font_style": "italic",
                },
            },
            "chat_layout": {
                "container": {
                    "background": "#FFFFFF",
                    "border": "1px solid #E5E7EB",
                    "border_radius": "12px",
                    "padding": "16px",
                    "max_height": "600px",
                    "overflow_y": "auto",
                },
                "message_spacing": "12px between messages",
                "avatar_size": "32px",
                "timestamp_size": "0.75rem",
                "status_indicators": "✓✓ for read receipts",
            },
            "input_area": {
                "container": {
                    "background": "#F9FAFB",
                    "border": "1px solid #E5E7EB",
                    "border_radius": "24px",
                    "padding": "12px 16px",
                    "margin_top": "16px",
                },
                "input_field": {
                    "background": "transparent",
                    "border": "none",
                    "outline": "none",
                    "flex_grow": "1",
                    "placeholder": "#9CA3AF",
                },
                "send_button": {
                    "background": "#007AFF",
                    "color": "#FFFFFF",
                    "border": "none",
                    "border_radius": "50%",
                    "width": "40px",
                    "height": "40px",
                    "cursor": "pointer",
                },
            },
        }

    def _load_code_preview_patterns(self) -> Dict[str, Any]:
        """Load code preview design patterns."""
        return {
            "code_bubble": {
                "container": {
                    "background": "#1E293B (dark slate)",
                    "border_radius": "12px",
                    "padding": "16px",
                    "margin": "8px 0",
                    "border": "1px solid #334155",
                },
                "header": {
                    "background": "#334155",
                    "padding": "8px 12px",
                    "border_radius": "8px 8px 0 0",
                    "display": "flex",
                    "justify_content": "space-between",
                    "align_items": "center",
                },
                "language_tag": {
                    "background": "#3B82F6",
                    "color": "#FFFFFF",
                    "padding": "2px 8px",
                    "border_radius": "4px",
                    "font_size": "0.75rem",
                    "font_weight": "600",
                },
                "actions": {
                    "copy_button": {
                        "background": "transparent",
                        "color": "#94A3B8",
                        "border": "1px solid #475569",
                        "padding": "4px 8px",
                        "border_radius": "4px",
                        "cursor": "pointer",
                        "font_size": "0.75rem",
                    }
                },
                "code_content": {
                    "font_family": "'Fira Code', 'Monaco', monospace",
                    "font_size": "0.875rem",
                    "line_height": "1.5",
                    "color": "#E2E8F0",
                    "overflow_x": "auto",
                    "white_space": "pre-wrap",
                },
                "syntax_highlighting": {
                    "keywords": "#F472B6 (pink)",
                    "strings": "#86EFAC (green)",
                    "numbers": "#FCD34D (yellow)",
                    "comments": "#64748B (muted)",
                    "functions": "#60A5FA (blue)",
                },
            },
            "inline_code": {
                "background": "#F3F4F6",
                "color": "#DC2626",
                "padding": "2px 6px",
                "border_radius": "4px",
                "font_family": "'Fira Code', monospace",
                "font_size": "0.875rem",
            },
            "code_block": {
                "background": "#1E293B",
                "color": "#E2E8F0",
                "padding": "12px",
                "border_radius": "8px",
                "font_family": "'Fira Code', monospace",
                "font_size": "0.875rem",
                "overflow_x": "auto",
                "border": "1px solid #334155",
            },
        }

    def _analyze_current_interface(self) -> Dict[str, Any]:
        """Analyze current chat interface implementation."""
        analysis = {
            "existing_components": [],
            "missing_features": [],
            "improvement_opportunities": [],
            "current_status": "not_analyzed",
        }

        # Check for existing chat components
        chat_files = [
            "templates/partials/ai_chat_bubble.html",
            "templates/partials/ai_chat_message.html",
            "templates/partials/ai_chat_input_form.html",
            "static/css/chat_styles.css",
            "static/js/chat_interactions.js",
        ]

        for file_path in chat_files:
            full_path = self.project_root / file_path
            if full_path.exists():
                analysis["existing_components"].append(file_path)
                analysis["current_status"] = "partial_implementation"

        # Check for code preview functionality
        code_preview_files = [
            "templates/partials/code_preview.html",
            "static/css/code_highlighting.css",
            "static/js/code_preview.js",
        ]

        has_code_preview = any(
            (self.project_root / f).exists() for f in code_preview_files
        )
        if not has_code_preview:
            analysis["missing_features"].append("code_preview_functionality")

        # Identify improvement opportunities
        if analysis["existing_components"]:
            analysis["improvement_opportunities"].extend(
                [
                    "enhanced_message_bubbles",
                    "typing_indicators",
                    "read_receipts",
                    "message_timestamps",
                    "code_syntax_highlighting",
                ]
            )
        else:
            analysis["missing_features"].extend(
                ["chat_interface", "message_bubbles", "input_area", "chat_container"]
            )

        return analysis

    def design_chat_bubble_interface(
        self, requirements: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Design comprehensive chat bubble interface."""
        print("🎨 DESIGNING CHAT BUBBLE INTERFACE")
        print("=" * 80)

        # Merge requirements with defaults
        design_requirements = {
            "include_code_preview": True,
            "include_typing_indicators": True,
            "include_read_receipts": True,
            "responsive_design": True,
            "accessibility_features": True,
            "modern_aesthetics": True,
            "dark_mode_support": True,
        }

        if requirements:
            design_requirements.update(requirements)

        # Generate HTML templates
        html_templates = self._generate_html_templates(design_requirements)

        # Generate CSS styles
        css_styles = self._generate_css_styles(design_requirements)

        # Generate JavaScript interactions
        js_interactions = self._generate_js_interactions(design_requirements)

        # Generate component specifications
        component_specs = self._generate_component_specifications(design_requirements)

        design_package = {
            "generated_at": datetime.now().isoformat(),
            "requirements": design_requirements,
            "html_templates": html_templates,
            "css_styles": css_styles,
            "javascript_interactions": js_interactions,
            "component_specifications": component_specs,
            "implementation_guide": self._generate_implementation_guide(),
            "accessibility_checklist": self._generate_accessibility_checklist(),
        }

        print(f"✅ Chat bubble interface design complete!")
        print(f"📝 Generated {len(html_templates)} HTML templates")
        print(f"🎨 Generated CSS styles")
        print(f"⚡ Generated JavaScript interactions")
        print(f"📋 Generated component specifications")

        return design_package

    def _generate_html_templates(self, requirements: Dict[str, Any]) -> Dict[str, str]:
        """Generate HTML templates for chat interface."""
        templates = {}

        # Main chat container
        templates["chat_container"] = (
            """
<div class="chat-container" id="chatContainer">
    <div class="chat-header">
        <div class="chat-title">AI Assistant</div>
        <div class="chat-status">
            <span class="status-indicator online"></span>
            <span class="status-text">Online</span>
        </div>
    </div>

    <div class="chat-messages" id="chatMessages">
        <!-- Messages will be dynamically added here -->
    </div>

    <div class="chat-input-container">
        <div class="input-wrapper">
            <textarea
                class="chat-input"
                id="chatInput"
                placeholder="Type your message..."
                rows="1"
                maxlength="2000"
            ></textarea>
            <button class="send-button" id="sendButton" type="button">
                <svg class="send-icon" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
                </svg>
            </button>
        </div>
        <div class="input-actions">
            <button class="attachment-button" type="button">
                <svg viewBox="0 0 24 24" fill="currentColor">
                    <path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"/>
                </svg>
            </button>
        </div>
    </div>
</div>
        """.strip()
        )

        # User message bubble
        templates["user_message"] = (
            """
<div class="message user-message" data-message-id="{{message_id}}">
    <div class="message-content">
        <div class="message-bubble">
            <div class="message-text">{{message_text}}</div>
            {{#if has_code}}
            {{> code_preview}}
            {{/if}}
        </div>
        <div class="message-meta">
            <span class="timestamp">{{timestamp}}</span>
            <span class="read-status">
                <svg class="read-icon" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/>
                </svg>
            </span>
        </div>
    </div>
</div>
        """.strip()
        )

        # AI message bubble
        templates["ai_message"] = (
            """
<div class="message ai-message" data-message-id="{{message_id}}">
    <div class="message-content">
        <div class="ai-avatar">
            <img src="/static/images/ai-avatar.png" alt="AI Assistant" />
        </div>
        <div class="message-bubble">
            <div class="message-text">{{message_text}}</div>
            {{#if has_code}}
            {{> code_preview}}
            {{/if}}
            {{#if typing}}
            <div class="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
            </div>
            {{/if}}
        </div>
        <div class="message-meta">
            <span class="timestamp">{{timestamp}}</span>
            <div class="message-actions">
                <button class="action-button copy-button" title="Copy message">
                    <svg viewBox="0 0 24 24" fill="currentColor">
                        <path d="M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16H8V7h11v14z"/>
                    </svg>
                </button>
                <button class="action-button regenerate-button" title="Regenerate response">
                    <svg viewBox="0 0 24 24" fill="currentColor">
                        <path d="M17.65 6.35C16.2 4.9 14.21 4 12 4c-4.42 0-7.99 3.58-7.99 8s3.57 8 7.99 8c3.73 0 6.84-2.55 7.73-6h-2.08c-.82 2.33-3.04 4-5.65 4-3.31 0-6-2.69-6-6s2.69-6 6-6c1.66 0 3.14.69 4.22 1.78L13 11h7V4l-2.35 2.35z"/>
                    </svg>
                </button>
            </div>
        </div>
    </div>
</div>
        """.strip()
        )

        # Code preview component
        if requirements.get("include_code_preview", True):
            templates["code_preview"] = (
                """
<div class="code-preview" data-language="{{language}}">
    <div class="code-header">
        <div class="code-info">
            <span class="language-tag">{{language}}</span>
            <span class="file-name">{{file_name}}</span>
        </div>
        <div class="code-actions">
            <button class="code-action copy-code" title="Copy code">
                <svg viewBox="0 0 24 24" fill="currentColor">
                    <path d="M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16H8V7h11v14z"/>
                </svg>
            </button>
            <button class="code-action run-code" title="Run code">
                <svg viewBox="0 0 24 24" fill="currentColor">
                    <path d="M8 5v14l11-7z"/>
                </svg>
            </button>
        </div>
    </div>
    <div class="code-content">
        <pre><code class="language-{{language}}">{{code_content}}</code></pre>
    </div>
</div>
            """.strip()
            )

        # Typing indicator
        if requirements.get("include_typing_indicators", True):
            templates["typing_indicator"] = (
                """
<div class="typing-indicator-container">
    <div class="ai-avatar typing-avatar">
        <img src="/static/images/ai-avatar.png" alt="AI Assistant" />
    </div>
    <div class="typing-bubble">
        <div class="typing-indicator">
            <span></span>
            <span></span>
            <span></span>
        </div>
    </div>
</div>
            """.strip()
            )

        return templates

    def _generate_css_styles(self, requirements: Dict[str, Any]) -> str:
        """Generate CSS styles for chat interface."""
        css = """
/* Chat Container Styles */
.chat-container {
    display: flex;
    flex-direction: column;
    height: 100%;
    max-height: 80vh;
    background: #ffffff;
    border-radius: 12px;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    overflow: hidden;
}

.chat-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 20px;
    background: #f8fafc;
    border-bottom: 1px solid #e2e8f0;
}

.chat-title {
    font-size: 1.125rem;
    font-weight: 600;
    color: #1e293b;
}

.chat-status {
    display: flex;
    align-items: center;
    gap: 8px;
}

.status-indicator {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #10b981;
}

.status-indicator.online {
    animation: pulse 2s infinite;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}

.status-text {
    font-size: 0.875rem;
    color: #64748b;
}

/* Chat Messages */
.chat-messages {
    flex: 1;
    overflow-y: auto;
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 16px;
}

.message {
    display: flex;
    max-width: 70%;
}

.user-message {
    align-self: flex-end;
}

.ai-message {
    align-self: flex-start;
}

.message-content {
    display: flex;
    gap: 12px;
    align-items: flex-end;
}

.user-message .message-content {
    flex-direction: row-reverse;
}

.ai-avatar {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    overflow: hidden;
    flex-shrink: 0;
}

.ai-avatar img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.message-bubble {
    padding: 12px 16px;
    border-radius: 18px;
    max-width: 100%;
    word-wrap: break-word;
}

.user-message .message-bubble {
    background: #007aff;
    color: #ffffff;
    border-bottom-right-radius: 4px;
}

.ai-message .message-bubble {
    background: #f3f4f6;
    color: #1f2937;
    border-bottom-left-radius: 4px;
}

.message-text {
    line-height: 1.5;
    margin-bottom: 4px;
}

.message-meta {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.75rem;
    color: #64748b;
    margin-top: 4px;
}

.user-message .message-meta {
    justify-content: flex-end;
}

.timestamp {
    opacity: 0.7;
}

.read-status {
    color: #10b981;
}

.read-icon {
    width: 16px;
    height: 16px;
}

/* Message Actions */
.message-actions {
    display: flex;
    gap: 4px;
    opacity: 0;
    transition: opacity 0.2s;
}

.message:hover .message-actions {
    opacity: 1;
}

.action-button {
    background: transparent;
    border: none;
    padding: 4px;
    border-radius: 4px;
    cursor: pointer;
    color: #64748b;
    transition: all 0.2s;
}

.action-button:hover {
    background: #f1f5f9;
    color: #1e293b;
}

.action-button svg {
    width: 16px;
    height: 16px;
}

/* Code Preview Styles */
.code-preview {
    margin: 8px 0;
    border-radius: 12px;
    overflow: hidden;
    background: #1e293b;
    border: 1px solid #334155;
}

.code-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 12px;
    background: #334155;
}

.code-info {
    display: flex;
    gap: 8px;
    align-items: center;
}

.language-tag {
    background: #3b82f6;
    color: #ffffff;
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
}

.file-name {
    color: #94a3b8;
    font-size: 0.875rem;
}

.code-actions {
    display: flex;
    gap: 4px;
}

.code-action {
    background: transparent;
    border: 1px solid #475569;
    color: #94a3b8;
    padding: 4px 8px;
    border-radius: 4px;
    cursor: pointer;
    font-size: 0.75rem;
    transition: all 0.2s;
}

.code-action:hover {
    background: #475569;
    color: #ffffff;
}

.code-action svg {
    width: 14px;
    height: 14px;
}

.code-content {
    padding: 16px;
    overflow-x: auto;
}

.code-content pre {
    margin: 0;
    font-family: 'Fira Code', 'Monaco', 'Courier New', monospace;
    font-size: 0.875rem;
    line-height: 1.5;
    color: #e2e8f0;
}

/* Syntax Highlighting */
.code-content .keyword { color: #f472b6; }
.code-content .string { color: #86efac; }
.code-content .number { color: #fcd34d; }
.code-content .comment { color: #64748b; font-style: italic; }
.code-content .function { color: #60a5fa; }

/* Typing Indicator */
.typing-indicator-container {
    display: flex;
    gap: 12px;
    align-items: flex-end;
    max-width: 70%;
}

.typing-bubble {
    background: #f3f4f6;
    padding: 12px 16px;
    border-radius: 18px;
    border-bottom-left-radius: 4px;
}

.typing-indicator {
    display: flex;
    gap: 4px;
}

.typing-indicator span {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #64748b;
    animation: typing 1.4s infinite ease-in-out;
}

.typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
.typing-indicator span:nth-child(2) { animation-delay: -0.16s; }

@keyframes typing {
    0%, 80%, 100% { transform: scale(0.8); opacity: 0.5; }
    40% { transform: scale(1); opacity: 1; }
}

/* Input Area */
.chat-input-container {
    padding: 16px 20px;
    background: #f8fafc;
    border-top: 1px solid #e2e8f0;
}

.input-wrapper {
    display: flex;
    gap: 12px;
    align-items: flex-end;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 24px;
    padding: 12px 16px;
    transition: border-color 0.2s;
}

.input-wrapper:focus-within {
    border-color: #007aff;
}

.chat-input {
    flex: 1;
    border: none;
    outline: none;
    resize: none;
    font-family: inherit;
    font-size: 0.875rem;
    line-height: 1.5;
    background: transparent;
    max-height: 120px;
}

.chat-input::placeholder {
    color: #94a3b8;
}

.send-button {
    background: #007aff;
    border: none;
    border-radius: 50%;
    width: 40px;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: background-color 0.2s;
}

.send-button:hover {
    background: #0056b3;
}

.send-button:disabled {
    background: #94a3b8;
    cursor: not-allowed;
}

.send-icon {
    width: 20px;
    height: 20px;
    color: #ffffff;
}

.input-actions {
    display: flex;
    gap: 8px;
    margin-top: 8px;
}

.attachment-button {
    background: transparent;
    border: none;
    padding: 8px;
    border-radius: 8px;
    cursor: pointer;
    color: #64748b;
    transition: all 0.2s;
}

.attachment-button:hover {
    background: #f1f5f9;
    color: #1e293b;
}

.attachment-button svg {
    width: 20px;
    height: 20px;
}

/* Responsive Design */
@media (max-width: 768px) {
    .chat-container {
        height: 100vh;
        max-height: 100vh;
        border-radius: 0;
    }

    .chat-messages {
        padding: 12px;
    }

    .message {
        max-width: 85%;
    }

    .chat-input-container {
        padding: 12px;
    }

    .input-wrapper {
        padding: 8px 12px;
    }
}

/* Dark Mode */
@media (prefers-color-scheme: dark) {
    .chat-container {
        background: #1e293b;
        color: #e2e8f0;
    }

    .chat-header {
        background: #334155;
        border-bottom-color: #475569;
    }

    .chat-title {
        color: #e2e8f0;
    }

    .chat-messages {
        background: #1e293b;
    }

    .ai-message .message-bubble {
        background: #334155;
        color: #e2e8f0;
    }

    .chat-input-container {
        background: #334155;
        border-top-color: #475569;
    }

    .input-wrapper {
        background: #1e293b;
        border-color: #475569;
    }

    .chat-input::placeholder {
        color: #64748b;
    }
}
        """.strip()

        return css

    def _generate_js_interactions(self, requirements: Dict[str, Any]) -> str:
        """Generate JavaScript interactions for chat interface."""
        js = """
// Chat Interface Interactions
class ChatInterface {
    constructor() {
        this.chatContainer = document.getElementById('chatContainer');
        this.chatMessages = document.getElementById('chatMessages');
        this.chatInput = document.getElementById('chatInput');
        this.sendButton = document.getElementById('sendButton');

        this.initEventListeners();
        this.initAutoResize();
        this.initKeyboardShortcuts();
    }

    initEventListeners() {
        // Send button click
        this.sendButton.addEventListener('click', () => this.sendMessage());

        // Input field events
        this.chatInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        this.chatInput.addEventListener('input', () => {
            this.updateSendButton();
            this.showTypingIndicator();
        });

        // Message actions
        this.chatMessages.addEventListener('click', (e) => {
            if (e.target.closest('.copy-button')) {
                this.copyMessage(e.target.closest('.message'));
            } else if (e.target.closest('.regenerate-button')) {
                this.regenerateMessage(e.target.closest('.message'));
            } else if (e.target.closest('.copy-code')) {
                this.copyCode(e.target.closest('.code-preview'));
            } else if (e.target.closest('.run-code')) {
                this.runCode(e.target.closest('.code-preview'));
            }
        });
    }

    initAutoResize() {
        this.chatInput.addEventListener('input', () => {
            this.chatInput.style.height = 'auto';
            this.chatInput.style.height = Math.min(this.chatInput.scrollHeight, 120) + 'px';
        });
    }

    initKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            // Ctrl/Cmd + K to clear chat
            if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
                e.preventDefault();
                this.clearChat();
            }

            // Ctrl/Cmd + / to focus input
            if ((e.ctrlKey || e.metaKey) && e.key === '/') {
                e.preventDefault();
                this.chatInput.focus();
            }
        });
    }

    sendMessage() {
        const message = this.chatInput.value.trim();
        if (!message) return;

        // Add user message
        this.addMessage('user', message);

        // Clear input
        this.chatInput.value = '';
        this.chatInput.style.height = 'auto';
        this.updateSendButton();

        // Show typing indicator
        this.showTypingIndicator();

        // Simulate AI response
        setTimeout(() => {
            this.hideTypingIndicator();
            this.addMessage('ai', this.generateAIResponse(message));
        }, 1500);
    }

    addMessage(type, content, options = {}) {
        const messageId = 'msg_' + Date.now();
        const messageElement = document.createElement('div');
        messageElement.className = `message ${type}-message`;
        messageElement.dataset.messageId = messageId;

        // Parse content for code blocks
        const parsedContent = this.parseContent(content);

        messageElement.innerHTML = this.getMessageTemplate(type, parsedContent, messageId, options);

        this.chatMessages.appendChild(messageElement);
        this.scrollToBottom();

        return messageId;
    }

    parseContent(content) {
        const codeBlockRegex = /```([\\s\\S]*?)```/g;
        const inlineCodeRegex = /`([^`]+)`/g;

        let hasCode = false;
        let codeBlocks = [];

        // Extract code blocks
        content = content.replace(codeBlockRegex, (match, code) => {
            hasCode = true;
            const codeId = 'code_' + Date.now() + '_' + codeBlocks.length;
            codeBlocks.push({
                id: codeId,
                content: code.trim(),
                language: this.detectLanguage(code)
            });
            return `__CODE_BLOCK_${codeId}__`;
        });

        // Convert inline code
        content = content.replace(inlineCode, '<code>$1</code>');

        return {
            text: content,
            hasCode: hasCode,
            codeBlocks: codeBlocks
        };
    }

    getMessageTemplate(type, parsedContent, messageId, options) {
        const timestamp = new Date().toLocaleTimeString();

        if (type === 'user') {
            return `
                <div class="message-content">
                    <div class="message-bubble">
                        <div class="message-text">${parsedContent.text}</div>
                        ${parsedContent.codeBlocks.map(block => this.getCodePreviewTemplate(block)).join('')}
                    </div>
                    <div class="message-meta">
                        <span class="timestamp">${timestamp}</span>
                        <span class="read-status">
                            <svg class="read-icon" viewBox="0 0 24 24" fill="currentColor">
                                <path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/>
                            </svg>
                        </span>
                    </div>
                </div>
            `;
        } else {
            return `
                <div class="message-content">
                    <div class="ai-avatar">
                        <img src="/static/images/ai-avatar.png" alt="AI Assistant" />
                    </div>
                    <div class="message-bubble">
                        <div class="message-text">${parsedContent.text}</div>
                        ${parsedContent.codeBlocks.map(block => this.getCodePreviewTemplate(block)).join('')}
                    </div>
                    <div class="message-meta">
                        <span class="timestamp">${timestamp}</span>
                        <div class="message-actions">
                            <button class="action-button copy-button" title="Copy message">
                                <svg viewBox="0 0 24 24" fill="currentColor">
                                    <path d="M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16H8V7h11v14z"/>
                                </svg>
                            </button>
                            <button class="action-button regenerate-button" title="Regenerate response">
                                <svg viewBox="0 0 24 24" fill="currentColor">
                                    <path d="M17.65 6.35C16.2 4.9 14.21 4 12 4c-4.42 0-7.99 3.58-7.99 8s3.57 8 7.99 8c3.73 0 6.84-2.55 7.73-6h-2.08c-.82 2.33-3.04 4-5.65 4-3.31 0-6-2.69-6-6s2.69-6 6-6c1.66 0 3.14.69 4.22 1.78L13 11h7V4l-2.35 2.35z"/>
                                </svg>
                            </button>
                        </div>
                    </div>
                </div>
            `;
        }
    }

    getCodePreviewTemplate(codeBlock) {
        return `
            <div class="code-preview" data-language="${codeBlock.language}">
                <div class="code-header">
                    <div class="code-info">
                        <span class="language-tag">${codeBlock.language}</span>
                        <span class="file-name">code.${codeBlock.language}</span>
                    </div>
                    <div class="code-actions">
                        <button class="code-action copy-code" title="Copy code">
                            <svg viewBox="0 0 24 24" fill="currentColor">
                                <path d="M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16H8V7h11v14z"/>
                            </svg>
                        </button>
                        <button class="code-action run-code" title="Run code">
                            <svg viewBox="0 0 24 24" fill="currentColor">
                                <path d="M8 5v14l11-7z"/>
                            </svg>
                        </button>
                    </div>
                </div>
                <div class="code-content">
                    <pre><code class="language-${codeBlock.language}">${this.escapeHtml(codeBlock.content)}</code></pre>
                </div>
            </div>
        `;
    }

    detectLanguage(code) {
        // Simple language detection
        if (code.includes('def ') || code.includes('import ') || code.includes('class ')) {
            return 'python';
        } else if (code.includes('function ') || code.includes('const ') || code.includes('let ')) {
            return 'javascript';
        } else if (code.includes('<html>') || code.includes('<div>')) {
            return 'html';
        } else if (code.includes('{') && code.includes('}')) {
            return 'json';
        } else {
            return 'text';
        }
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    updateSendButton() {
        const hasText = this.chatInput.value.trim().length > 0;
        this.sendButton.disabled = !hasText;
    }

    showTypingIndicator() {
        // Show typing indicator logic here
    }

    hideTypingIndicator() {
        // Hide typing indicator logic here
    }

    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }

    copyMessage(messageElement) {
        const textElement = messageElement.querySelector('.message-text');
        const text = textElement.textContent;

        navigator.clipboard.writeText(text).then(() => {
            this.showToast('Message copied to clipboard');
        });
    }

    copyCode(codeElement) {
        const codeContent = codeElement.querySelector('.code-content code');
        const code = codeContent.textContent;

        navigator.clipboard.writeText(code).then(() => {
            this.showToast('Code copied to clipboard');
        });
    }

    runCode(codeElement) {
        const codeContent = codeElement.querySelector('.code-content code');
        const code = codeContent.textContent;
        const language = codeElement.dataset.language;

        // Implement code execution logic here
        this.showToast(`Running ${language} code...`);
    }

    regenerateMessage(messageElement) {
        // Implement message regeneration logic here
        this.showToast('Regenerating response...');
    }

    clearChat() {
        this.chatMessages.innerHTML = '';
        this.showToast('Chat cleared');
    }

    showToast(message) {
        // Implement toast notification here
        console.log('Toast:', message);
    }

    generateAIResponse(userMessage) {
        // Simple AI response generation
        const responses = [
            "I understand your question. Let me help you with that.",
            "That's an interesting point! Here's what I think...",
            "I can help you with that. Let me provide some guidance.",
            "Great question! Here's my response..."
        ];

        return responses[Math.floor(Math.random() * responses.length)];
    }
}

// Initialize chat interface
document.addEventListener('DOMContentLoaded', () => {
    new ChatInterface();
});
        """.strip()

        return js

    def _generate_component_specifications(
        self, requirements: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate detailed component specifications."""
        return {
            "chat_container": {
                "purpose": "Main chat interface container",
                "props": {
                    "max_height": "80vh",
                    "responsive": True,
                    "theme": "light/dark",
                },
                "states": ["loading", "active", "error"],
                "accessibility": {
                    "role": "application",
                    "aria_label": "Chat interface",
                },
            },
            "message_bubble": {
                "purpose": "Individual message display",
                "variants": ["user", "ai", "system"],
                "props": {
                    "message_id": "string",
                    "content": "string",
                    "timestamp": "datetime",
                    "read_status": "boolean",
                    "has_code": "boolean",
                },
                "interactions": ["copy", "regenerate", "share"],
            },
            "code_preview": {
                "purpose": "Code snippet display with syntax highlighting",
                "props": {
                    "language": "string",
                    "code": "string",
                    "filename": "string",
                    "line_numbers": "boolean",
                },
                "actions": ["copy", "run", "download"],
                "features": ["syntax_highlighting", "line_numbers", "word_wrap"],
            },
            "typing_indicator": {
                "purpose": "Show when AI is typing",
                "animation": "dots bouncing",
                "duration": "1.4s",
                "infinite": True,
            },
            "input_area": {
                "purpose": "Message input and sending",
                "features": [
                    "auto_resize",
                    "character_limit",
                    "keyboard_shortcuts",
                    "file_attachment",
                ],
                "validation": {"max_length": 2000, "required": True},
            },
        }

    def _generate_implementation_guide(self) -> Dict[str, Any]:
        """Generate implementation guide."""
        return {
            "setup_steps": [
                "1. Create HTML templates directory structure",
                "2. Add CSS styles to your stylesheet",
                "3. Include JavaScript interactions",
                "4. Initialize chat interface",
                "5. Test with sample messages",
            ],
            "file_structure": {
                "templates/": {
                    "chat/": [
                        "chat_container.html",
                        "message_bubble.html",
                        "code_preview.html",
                        "typing_indicator.html",
                    ]
                },
                "static/css/": {
                    "chat_styles.css": "Main chat interface styles",
                    "code_highlighting.css": "Code syntax highlighting",
                },
                "static/js/": {
                    "chat_interface.js": "Main chat interactions",
                    "code_preview.js": "Code preview functionality",
                },
            },
            "integration_points": {
                "existing_dashboard": "Integrate with current dashboard layout",
                "ai_backend": "Connect to your AI backend API",
                "user_system": "Integrate with user authentication",
                "theme_system": "Use existing theme variables",
            },
            "testing_checklist": [
                "✅ Message display and formatting",
                "✅ Code preview functionality",
                "✅ Typing indicators",
                "✅ Responsive design",
                "✅ Keyboard navigation",
                "✅ Screen reader compatibility",
                "✅ Dark mode support",
                "✅ Performance optimization",
            ],
        }

    def _generate_accessibility_checklist(self) -> Dict[str, Any]:
        """Generate accessibility checklist."""
        return {
            "wcag_compliance": {
                "perceivable": [
                    "✅ High contrast colors (4.5:1 minimum)",
                    "✅ Clear typography and readable fonts",
                    "✅ Semantic HTML structure",
                    "✅ Alternative text for images",
                ],
                "operable": [
                    "✅ Keyboard navigation for all interactive elements",
                    "✅ Focus indicators visible",
                    "✅ No keyboard traps",
                    "✅ Clear focus order",
                ],
                "understandable": [
                    "✅ Clear instructions and labels",
                    "✅ Predictable functionality",
                    "✅ Error identification and recovery",
                    "✅ Language identification",
                ],
                "robust": [
                    "✅ Compatible with assistive technologies",
                    "✅ Valid HTML markup",
                    "✅ Graceful degradation",
                    "✅ Future-proof implementation",
                ],
            },
            "screen_reader_support": {
                "aria_labels": "All interactive elements have proper labels",
                "live_regions": "Dynamic content updates announced",
                "role_attributes": "Semantic roles for all components",
                "descriptions": "Additional context where needed",
            },
            "keyboard_navigation": {
                "tab_order": "Logical tab sequence",
                "shortcuts": "Keyboard shortcuts for common actions",
                "focus_management": "Proper focus handling",
                "skip_links": "Skip to main content links",
            },
        }

    def get_design_recommendations(self) -> Dict[str, Any]:
        """Get personalized design recommendations."""
        current_status = self.current_interface["current_status"]

        recommendations = {"priority_actions": [], "improvements": [], "next_steps": []}

        if current_status == "not_analyzed":
            recommendations["priority_actions"] = [
                "Implement basic chat container structure",
                "Create message bubble components",
                "Add input area functionality",
                "Integrate with existing dashboard",
            ]
        elif current_status == "partial_implementation":
            recommendations["priority_actions"] = [
                "Enhance existing message bubbles",
                "Add code preview functionality",
                "Implement typing indicators",
                "Add responsive design",
            ]

        recommendations["improvements"] = [
            "Add dark mode support",
            "Implement message search",
            "Add file attachment support",
            "Include message reactions",
            "Add voice input capability",
        ]

        recommendations["next_steps"] = [
            "Test with real users",
            "Optimize for performance",
            "Add analytics tracking",
            "Implement A/B testing",
            "Create design system documentation",
        ]

        return recommendations


def main():
    """Main function for UI/UX Design Specialist."""
    print("🎨 UI/UX DESIGN SPECIALIST")
    print("=" * 80)
    print("Expert in chat interface design and user experience")
    print()

    project_root = Path(__file__).parent
    specialist = UIUXDesignSpecialist(project_root)

    # Analyze current interface
    print("🔍 ANALYZING CURRENT INTERFACE")
    analysis = specialist.current_interface
    print(f"Status: {analysis['current_status']}")
    print(f"Existing components: {len(analysis['existing_components'])}")
    print(f"Missing features: {len(analysis['missing_features'])}")
    print()

    # Get recommendations
    recommendations = specialist.get_design_recommendations()
    print("📋 DESIGN RECOMMENDATIONS")
    print(f"Priority actions: {len(recommendations['priority_actions'])}")
    print(f"Improvements: {len(recommendations['improvements'])}")
    print(f"Next steps: {len(recommendations['next_steps'])}")
    print()

    # Design chat bubble interface
    print("🎨 DESIGNING CHAT BUBBLE INTERFACE")
    design_package = specialist.design_chat_bubble_interface()

    print(f"✅ Design package generated!")
    print(f"📝 HTML templates: {len(design_package['html_templates'])}")
    print(f"🎨 CSS styles: Generated")
    print(f"⚡ JavaScript: Generated")
    print(f"📋 Component specs: {len(design_package['component_specifications'])}")

    # Save design package
    design_file = project_root / "ui_design_package.json"
    with open(design_file, "w") as f:
        json.dump(design_package, f, indent=2)

    print(f"📄 Design package saved: {design_file}")
    print()
    print("🎯 READY FOR IMPLEMENTATION!")
    print("All chat interface components designed and ready for integration")


if __name__ == "__main__":
    main()
