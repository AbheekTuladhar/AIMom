import React, { useState, useRef, useEffect } from 'react';
import MessageBubble from './MessageBubble';
import { sendMessage, startNewSession, getCurrentSessionId, handleRateLimit } from '../services/api';
import './ChatInterface.css';

const ChatInterface = () => {
  const [messages, setMessages] = useState([
    {
      id: 1,
      text: "Hi, honey! How are you doing today? I've missed you so much today and want to hear how you are doing! How's life going?",
      sender: 'ai',
      timestamp: new Date().toISOString()
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [sessionId, setSessionId] = useState(null);
  const [isConnected, setIsConnected] = useState(true);

  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  // Initialize session on component mount
  useEffect(() => {
    initializeSession();
  }, []);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Update local session ID when it changes
  useEffect(() => {
    const currentSession = getCurrentSessionId();
    if (currentSession !== sessionId) {
      setSessionId(currentSession);
    }
  }, [sessionId]);

  const initializeSession = async () => {
    try {
      await startNewSession();
      setIsConnected(true);
      setError(null);
    } catch (err) {
      console.error('Failed to initialize session:', err);
      setIsConnected(false);
      setError('Failed to connect to server. Please refresh the page.');
    }
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();

    if (!inputMessage.trim() || isLoading) return;

    const userMessage = {
      id: Date.now(),
      text: inputMessage.trim(),
      sender: 'user',
      timestamp: new Date().toISOString()
    };

    // Add user message to chat
    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);
    setError(null);

    try {
      // Send message to API
      const response = await sendMessage(userMessage.text);

      // Add AI response to chat
      const aiMessage = {
        id: Date.now() + 1,
        text: response.response,
        sender: 'ai',
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, aiMessage]);
      setIsConnected(true);
    } catch (err) {
      console.error('Error sending message:', err);

      // Check for rate limiting
      const rateLimitMessage = handleRateLimit(err);
      if (rateLimitMessage) {
        setError(rateLimitMessage);
      } else {
        setError(err.message || 'Failed to send message');
      }

      // Add error message to chat
      const errorMessage = {
        id: Date.now() + 1,
        text: "I'm sorry, I'm having trouble responding right now. Please try again in a moment. Love you!",
        sender: 'ai',
        timestamp: new Date().toISOString(),
        isError: true
      };

      setMessages(prev => [...prev, errorMessage]);

      // Check if it's a connection issue
      if (err.message?.includes('Network Error') || err.code === 'ECONNABORTED') {
        setIsConnected(false);
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleNewSession = async () => {
    try {
      setIsLoading(true);
      await startNewSession();

      setMessages([
        {
          id: 1,
          text: "Hi, honey! How are you doing today? I've missed you so much today and want to hear how you are doing! How's life going?",
          sender: 'ai',
          timestamp: new Date().toISOString()
        }
      ]);
      setError(null);
      setIsConnected(true);
    } catch (err) {
      console.error('Error starting new session:', err);
      setError('Failed to start new session. Please try again.');
      setIsConnected(false);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage(e);
    }
  };

  const retryConnection = async () => {
    setError(null);
    await initializeSession();
  };

  return (
    <div className="chat-interface">
      <div className="chat-header">
        <div className="header-content">
          <h1>AIMom</h1>
          <p>Your personal AI mother</p>
          {sessionId && (
            <div className="session-info">
              <span className={`connection-status ${isConnected ? 'connected' : 'disconnected'}`}>
                {isConnected ? '● Connected' : '● Disconnected'}
              </span>
            </div>
          )}
        </div>
        <div className="header-actions">
          <button
            className="new-session-btn"
            onClick={handleNewSession}
            disabled={isLoading}
            title="Start new conversation"
          >
            New Chat
          </button>
          {!isConnected && (
            <button
              className="retry-btn"
              onClick={retryConnection}
              disabled={isLoading}
              title="Retry connection"
            >
              Retry
            </button>
          )}
        </div>
      </div>

      <div className="chat-messages">
        {messages.map((message) => (
          <MessageBubble
            key={message.id}
            message={message.text}
            sender={message.sender}
            timestamp={message.timestamp}
            isError={message.isError}
          />
        ))}

        {isLoading && (
          <div className="loading-indicator">
            <div className="typing-dots">
              <span></span>
              <span></span>
              <span></span>
            </div>
            <span className="loading-text">AIMom is typing...</span>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {error && (
        <div className={`error-message ${error.includes('Rate limited') ? 'rate-limit-error' : ''}`}>
          <span>⚠️ {error}</span>
          <button onClick={() => setError(null)}>×</button>
        </div>
      )}

      <form className="chat-input-form" onSubmit={handleSendMessage}>
        <div className="input-container">
          <textarea
            ref={inputRef}
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder={isConnected ? "Share what's on your mind..." : "Reconnecting..."}
            className="message-input"
            rows="1"
            disabled={isLoading || !isConnected}
            maxLength="2000"
          />
          <button
            type="submit"
            className="send-button"
            disabled={!inputMessage.trim() || isLoading || !isConnected}
          >
            {isLoading ? '...' : 'Send'}
          </button>
        </div>
        <div className="input-info">
          <span className="char-count">
            {inputMessage.length}/2000
          </span>
          {sessionId && (
            <span className="session-id" title={`Session: ${sessionId}`}>
              Session active
            </span>
          )}
        </div>
      </form>
    </div>
  );
};

export default ChatInterface;
