from pydantic import BaseModel, Field
from typing import List, Optional

class ChatMessage(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000, description="The user's message")
    
class AIResponse(BaseModel):
    response: str = Field(..., description="The AI's response")
    
class ConversationHistory(BaseModel):
    messages: List[dict] = Field(default_factory=list, description="List of conversation messages")
    
class ErrorResponse(BaseModel):
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Additional error details")
