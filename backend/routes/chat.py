from fastapi import APIRouter, HTTPException, status
from models.schemas import ChatMessage, AIResponse, ErrorResponse, ConversationHistory
from services.gemini_service import gemini_service
from typing import List, Dict, Any
import logging
from datetime import datetime

# Configure logging
logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory storage for conversation history (per session)
# In production, you might want to use Redis or a database
conversation_sessions: Dict[str, List[Dict[str, Any]]] = {}

@router.post("/chat", response_model=AIResponse, responses={500: {"model": ErrorResponse}})
async def chat_with_ai(chat_message: ChatMessage):
    """
    Send a message to the AI assistant and get a response.
    
    Args:
        chat_message (ChatMessage): The user's message
        
    Returns:
        AIResponse: The AI's response
    """
    try:
        user_message = chat_message.message.strip()
        
        if not user_message:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Message cannot be empty"
            )
        
        # For now, using a single session. In production, you'd use session IDs
        session_id = "default"
        
        # Get conversation history
        history = conversation_sessions.get(session_id, [])
        
        # Get AI response
        ai_response = await gemini_service.get_gemini_response(user_message, history)
        
        # Update conversation history
        if session_id not in conversation_sessions:
            conversation_sessions[session_id] = []
        
        conversation_sessions[session_id].append({
            "sender": "user",
            "text": user_message,
            "timestamp": datetime.now().isoformat()
        })
        
        conversation_sessions[session_id].append({
            "sender": "ai",
            "text": ai_response,
            "timestamp": datetime.now().isoformat()
        })
        
        # Limit conversation history to prevent memory issues
        if len(conversation_sessions[session_id]) > 50:
            conversation_sessions[session_id] = conversation_sessions[session_id][-40:]
        
        logger.info(f"Successfully processed chat message for session {session_id}")
        
        return AIResponse(response=ai_response)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing chat message: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error occurred while processing your message"
        )

@router.post("/new-session")
async def new_chat_session():
    """
    Start a new chat session by clearing the conversation history.
    
    Returns:
        dict: Success message
    """
    try:
        session_id = "default"
        if session_id in conversation_sessions:
            del conversation_sessions[session_id]
        
        logger.info(f"Started new chat session: {session_id}")
        return {"message": "New chat session started successfully"}
        
    except Exception as e:
        logger.error(f"Error starting new session: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error starting new session"
        )

@router.get("/history", response_model=ConversationHistory)
async def get_conversation_history():
    """
    Get the current conversation history.
    
    Returns:
        ConversationHistory: The conversation history
    """
    try:
        session_id = "default"
        history = conversation_sessions.get(session_id, [])
        
        return ConversationHistory(messages=history)
        
    except Exception as e:
        logger.error(f"Error retrieving conversation history: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving conversation history"
        )
