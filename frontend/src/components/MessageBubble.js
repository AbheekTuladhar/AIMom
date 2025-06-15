import React from 'react';
import './MessageBubble.css';

const MessageBubble = ({ message, sender, timestamp }) => {
  const isUser = sender === 'user';
  
  return (
    <div className={`message-container ${isUser ? 'user-message' : 'ai-message'}`}>
      <div className={`message-bubble ${isUser ? 'user-bubble' : 'ai-bubble'}`}>
        <div className="message-content">
          {message}
        </div>
        {timestamp && (
          <div className="message-timestamp">
            {new Date(timestamp).toLocaleTimeString([], { 
              hour: '2-digit', 
              minute: '2-digit' 
            })}
          </div>
        )}
      </div>
      <div className="message-sender">
        {isUser ? 'You' : 'AIMom'}
      </div>
    </div>
  );
};

export default MessageBubble;
