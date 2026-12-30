import React, { useState } from 'react';
import './OrchestratorChat.css';

interface OrchestratorChatProps {
  onAIRequest: (prompt: string, agentType?: string) => Promise<string>;
}

export const OrchestratorChat: React.FC<OrchestratorChatProps> = ({ onAIRequest }) => {
  const [messages, setMessages] = useState<Array<{
    role: 'user' | 'orchestrator';
    message: string;
    timestamp: string;
  }>>([
    {
      role: 'orchestrator',
      message: '👋 Welcome to the AI Orchestrator Chat! I can coordinate multiple AI agents to handle complex tasks. How can I help you today?',
      timestamp: new Date().toLocaleTimeString()
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSendMessage = async () => {
    if (!inputMessage.trim()) return;

    const userMessage = {
      role: 'user' as const,
      message: inputMessage,
      timestamp: new Date().toLocaleTimeString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setLoading(true);

    try {
      const response = await onAIRequest(inputMessage, 'orchestrator');

      const orchestratorResponse = {
        role: 'orchestrator' as const,
        message: response,
        timestamp: new Date().toLocaleTimeString()
      };

      setMessages(prev => [...prev, orchestratorResponse]);
    } catch (error) {
      const errorResponse = {
        role: 'orchestrator' as const,
        message: '❌ Sorry, I encountered an error processing your request. Please try again.',
        timestamp: new Date().toLocaleTimeString()
      };
      setMessages(prev => [...prev, errorResponse]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="orchestrator-chat">
      <div className="chat-header">
        <h2>🎭 AI Orchestrator Chat</h2>
        <p>Direct communication with the AI Orchestrator for complex task coordination</p>
      </div>

      <div className="chat-container">
        <div className="messages-container">
          {messages.map((msg, index) => (
            <div key={index} className={`message ${msg.role}`}>
              <div className="message-header">
                <span className="message-role">
                  {msg.role === 'user' ? '👤 User' : '🤖 Orchestrator'}
                </span>
                <span className="message-time">{msg.timestamp}</span>
              </div>
              <div className="message-content">
                {msg.message.split('\n').map((line, lineIndex) => (
                  <div key={lineIndex}>{line}</div>
                ))}
              </div>
            </div>
          ))}

          {loading && (
            <div className="message orchestrator">
              <div className="message-header">
                <span className="message-role">🤖 Orchestrator</span>
                <span className="message-time">{new Date().toLocaleTimeString()}</span>
              </div>
              <div className="message-content">
                <div className="typing-indicator">
                  🧠 Processing your request...
                </div>
              </div>
            </div>
          )}
        </div>

        <div className="chat-input">
          <div className="input-container">
            <textarea
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              placeholder="Type your message to the AI Orchestrator..."
              rows={3}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleSendMessage();
                }
              }}
            />
            <button
              onClick={handleSendMessage}
              disabled={loading || !inputMessage.trim()}
              className="send-button"
            >
              {loading ? '🔄' : '📤'}
            </button>
          </div>

          <div className="quick-actions">
            <button
              onClick={() => setInputMessage('Analyze system performance and suggest optimizations')}
              className="quick-action-btn"
            >
              📊 Analyze Performance
            </button>
            <button
              onClick={() => setInputMessage('Generate a comprehensive security report')}
              className="quick-action-btn"
            >
              🛡️ Security Report
            </button>
            <button
              onClick={() => setInputMessage('Coordinate agents to implement a new feature')}
              className="quick-action-btn"
            >
              🚀 Implement Feature
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
