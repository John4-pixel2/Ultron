// Chat Interface JavaScript - Extracted from UI Design Package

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
                        <div style="width: 32px; height: 32px; border-radius: 50%; background: #007aff; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold;">AI</div>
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

// Initialize chat interface when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    // Only initialize if we're in the chat interface
    if (document.getElementById('chatContainer')) {
        new ChatInterface();
    }
});
