from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class ChatMessage(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000, description="The user's message")

class AIResponse(BaseModel):
    response: str = Field(..., description="The AI's response")
    session_id: Optional[str] = Field(None, description="Session ID for the conversation")
    timestamp: Optional[str] = Field(default_factory=lambda: datetime.now().isoformat(), description="Response timestamp")

class SessionResponse(BaseModel):
    session_id: str = Field(..., description="The session ID")
    message: str = Field(..., description="Success message")
    created_at: Optional[str] = Field(default_factory=lambda: datetime.now().isoformat(), description="Session creation timestamp")

class ConversationHistory(BaseModel):
    session_id: Optional[str] = Field(None, description="Session ID")
    messages: List[Dict[str, Any]] = Field(default_factory=list, description="List of conversation messages")
    total_messages: Optional[int] = Field(None, description="Total number of messages in the conversation")

class SessionInfo(BaseModel):
    session_id: str = Field(..., description="Session ID")
    created_at: str = Field(..., description="Session creation timestamp")
    last_activity: str = Field(..., description="Last activity timestamp")
    message_count: int = Field(..., description="Number of messages in the session")

class ErrorResponse(BaseModel):
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Additional error details")
    timestamp: Optional[str] = Field(default_factory=lambda: datetime.now().isoformat(), description="Error timestamp")

class HealthCheck(BaseModel):
    status: str = Field(..., description="Health status")
    service: str = Field(..., description="Service name")
    version: str = Field(..., description="API version")
    timestamp: int = Field(..., description="Unix timestamp")

class RateLimitInfo(BaseModel):
    limit: int = Field(..., description="Rate limit")
    remaining: int = Field(..., description="Remaining requests")
    reset_time: int = Field(..., description="Reset time in seconds")
