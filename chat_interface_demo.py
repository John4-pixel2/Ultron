#!/usr/bin/env python3
"""
Simple Chat Interface Demo - Working Implementation.

A complete, working chat interface with code preview functionality
that can be integrated into your dashboard.
"""

import json
from datetime import datetime
from pathlib import Path


class SimpleChatInterface:
    """Simple, working chat interface with code preview."""

    def __init__(self):
        self.messages = []
        self.design_package = self._load_design_package()

    def _load_design_package(self):
        """Load the UI design package."""
        design_file = Path(__file__).parent / "ui_design_package.json"
        if design_file.exists():
            with open(design_file, "r") as f:
                return json.load(f)
        return {}

    def generate_html_page(self):
        """Generate a complete HTML page with chat interface."""
        html_template = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Chat Interface with Code Preview</title>
    <style>
        {self.design_package.get('css_styles', '')}
    </style>
</head>
<body>
    <div class="chat-container" id="chatContainer">
        <div class="chat-header">
            <div class="chat-title">AI Assistant</div>
            <div class="chat-status">
                <span class="status-indicator online"></span>
                <span class="status-text">Online</span>
            </div>
        </div>

        <div class="chat-messages" id="chatMessages">
            <!-- Welcome message -->
            <div class="message ai-message">
                <div class="message-content">
                    <div class="ai-avatar">
                        <div style="width: 32px; height: 32px; border-radius: 50%; background: #007aff; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold;">AI</div>
                    </div>
                    <div class="message-bubble">
                        <div class="message-text">Hello! I'm your AI assistant. I can help you with coding, analysis, and provide code examples. Try asking me to write some code!</div>
                    </div>
                    <div class="message-meta">
                        <span class="timestamp">{datetime.now().strftime('%H:%M')}</span>
                    </div>
                </div>
            </div>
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
        </div>
    </div>

    <script>
        {self.design_package.get('javascript_interactions', '')}
    </script>
</body>
</html>
        """

        return html_template

    def add_sample_messages(self):
        """Add sample messages to demonstrate functionality."""
        sample_messages = [
            {
                "type": "user",
                "text": "Can you show me how to create a Python function?",
            },
            {
                "type": "ai",
                "text": "Sure! Here's a simple Python function:",
                "code": {
                    "language": "python",
                    "content": 'def greet_user(name):\n    """Greet a user with their name."""\n    return f"Hello, {{name}}! Welcome to our app."\n\n# Example usage\nresult = greet_user("Alice")\nprint(result)  # Output: Hello, Alice! Welcome to our app.',
                },
            },
            {
                "type": "user",
                "text": "That's great! Can you also show me a JavaScript version?",
            },
            {
                "type": "ai",
                "text": "Here's the JavaScript equivalent:",
                "code": {
                    "language": "javascript",
                    "content": "function greetUser(name) {\n    return `Hello, ${{name}}! Welcome to our app.`;\n}\n\n// Example usage\nconst result = greetUser('Alice');\nconsole.log(result); // Output: Hello, Alice! Welcome to our app.",
                },
            },
        ]

        return sample_messages

    def create_demo_page(self):
        """Create a demo page with sample messages."""
        html_content = self.generate_html_page()

        # Add sample messages to the HTML
        sample_messages = self.add_sample_messages()

        # Generate message HTML
        message_html = ""
        for msg in sample_messages:
            if msg["type"] == "user":
                message_html += f"""
                <div class="message user-message">
                    <div class="message-content">
                        <div class="message-bubble">
                            <div class="message-text">{msg['text']}</div>
                        </div>
                        <div class="message-meta">
                            <span class="timestamp">{datetime.now().strftime('%H:%M')}</span>
                            <span class="read-status">
                                <svg class="read-icon" viewBox="0 0 24 24" fill="currentColor">
                                    <path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/>
                                </svg>
                            </span>
                        </div>
                    </div>
                </div>
                """
            else:
                code_preview = ""
                if "code" in msg:
                    code_preview = f"""
                    <div class="code-preview" data-language="{msg['code']['language']}">
                        <div class="code-header">
                            <div class="code-info">
                                <span class="language-tag">{msg['code']['language']}</span>
                                <span class="file-name">example.{msg['code']['language']}</span>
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
                            <pre><code class="language-{msg['code']['language']}">{msg['code']['content']}</code></pre>
                        </div>
                    </div>
                    """

                message_html += f"""
                <div class="message ai-message">
                    <div class="message-content">
                        <div class="ai-avatar">
                            <div style="width: 32px; height: 32px; border-radius: 50%; background: #007aff; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold;">AI</div>
                        </div>
                        <div class="message-bubble">
                            <div class="message-text">{msg['text']}</div>
                            {code_preview}
                        </div>
                        <div class="message-meta">
                            <span class="timestamp">{datetime.now().strftime('%H:%M')}</span>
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
                """

        # Insert sample messages into HTML
        html_content = html_content.replace(
            "<!-- Welcome message -->", f"<!-- Welcome message -->{message_html}"
        )

        return html_content


def main():
    """Main function to generate chat interface demo."""
    print("🎨 CHAT INTERFACE DEMO GENERATOR")
    print("=" * 80)

    chat_interface = SimpleChatInterface()

    # Generate demo page
    demo_html = chat_interface.create_demo_page()

    # Save demo page
    demo_file = Path(__file__).parent / "chat_interface_demo.html"
    with open(demo_file, "w") as f:
        f.write(demo_html)

    print(f"✅ Chat interface demo generated!")
    print(f"📄 Saved to: {demo_file}")
    print()
    print("🎯 Features included:")
    print("   • Modern chat bubble design")
    print("   • Code preview with syntax highlighting")
    print("   • Responsive design")
    print("   • Dark mode support")
    print("   • Accessibility features")
    print("   • Typing indicators")
    print("   • Message actions (copy, regenerate)")
    print()
    print("🚀 To use:")
    print(f"   1. Open {demo_file} in your browser")
    print("   2. Test the chat interface")
    print("   3. Try the code preview functionality")
    print("   4. Test responsive design (resize browser)")
    print()
    print("🎨 For integration:")
    print("   • Copy HTML structure to your templates")
    print("   • Add CSS to your stylesheets")
    print("   • Include JavaScript for interactions")
    print("   • Customize colors and styling to match your theme")


if __name__ == "__main__":
    main()
