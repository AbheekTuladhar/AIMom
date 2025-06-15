from fastapi import APIRouter, HTTPException, status, Request, Header
from models.schemas import ChatMessage, AIResponse, ErrorResponse, ConversationHistory, SessionResponse
from services.gemini_service import gemini_service
from services.session_service import session_service
from typing import List, Dict, Any, Optional
from slowapi import Limiter
from slowapi.util import get_remote_address
import logging
from datetime import datetime

# Configure logging
logger = logging.getLogger(__name__)

router = APIRouter()

# Create rate limiter
limiter = Limiter(key_func=get_remote_address)

@router.post("/chat", response_model=AIResponse, responses={500: {"model": ErrorResponse}})
@limiter.limit("10/minute")
async def chat_with_ai(
    request: Request,
    chat_message: ChatMessage,
    session_id: Optional[str] = Header(None, alias="X-Session-ID")
):
    """
    Send a message to the AI assistant and get a response.

    Args:
        request: FastAPI request object
        chat_message (ChatMessage): The user's message
        session_id: Optional session ID from header

    Returns:
        AIResponse: The AI's response with session information
    """
    try:
        user_message = chat_message.message.strip()

        if not user_message:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Message cannot be empty"
            )

        # Create new session if none provided
        if not session_id:
            session_id = session_service.create_session()
            logger.info(f"Created new session: {session_id}")
        else:
            # Validate existing session
            session = session_service.get_session(session_id)
            if not session:
                # Session expired or invalid, create new one
                session_id = session_service.create_session()
                logger.info(f"Session {session_id} not found, created new session")

        # Update session activity
        session_service.update_session_activity(session_id)

        # Get conversation history
        history = session_service.get_conversation_history(session_id)

        # Add user message to session
        if not session_service.add_message_to_session(session_id, "user", user_message):
            logger.error(f"Failed to add user message to session {session_id}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save message"
            )

        # Get AI response
        ai_response = await gemini_service.get_gemini_response(user_message, history)

        # Add AI response to session
        if not session_service.add_message_to_session(session_id, "ai", ai_response):
            logger.error(f"Failed to add AI response to session {session_id}")

        logger.info(f"Successfully processed chat message for session {session_id}")

        return AIResponse(response=ai_response, session_id=session_id)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing chat message: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error occurred while processing your message"
        )

@router.post("/new-session", response_model=SessionResponse)
@limiter.limit("5/minute")
async def new_chat_session(request: Request):
    """
    Start a new chat session.

    Args:
        request: FastAPI request object

    Returns:
        SessionResponse: New session information
    """
    try:
        session_id = session_service.create_session()

        logger.info(f"Started new chat session: {session_id}")
        return SessionResponse(
            session_id=session_id,
            message="New chat session started successfully"
        )

    except Exception as e:
        logger.error(f"Error starting new session: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error starting new session"
        )

@router.get("/history/{session_id}", response_model=ConversationHistory)
@limiter.limit("20/minute")
async def get_conversation_history(request: Request, session_id: str):
    """
    Get the conversation history for a specific session.

    Args:
        request: FastAPI request object
        session_id: The session ID

    Returns:
        ConversationHistory: The conversation history
    """
    try:
        # Validate session exists
        session = session_service.get_session(session_id)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found or expired"
            )

        # Update session activity
        session_service.update_session_activity(session_id)

        history = session_service.get_conversation_history(session_id)

        return ConversationHistory(
            session_id=session_id,
            messages=history,
            total_messages=len(history)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving conversation history: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving conversation history"
        )

@router.delete("/session/{session_id}")
@limiter.limit("10/minute")
async def delete_session(request: Request, session_id: str):
    """
    Delete a chat session and its history.

    Args:
        request: FastAPI request object
        session_id: The session ID to delete

    Returns:
        dict: Success message
    """
    try:
        if not session_service.clear_session(session_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )

        logger.info(f"Deleted session: {session_id}")
        return {"message": "Session deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting session: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error deleting session"
        )

@router.post("/cleanup-sessions")
@limiter.limit("2/minute")
async def cleanup_expired_sessions(request: Request):
    """
    Cleanup expired sessions (admin endpoint).

    Args:
        request: FastAPI request object

    Returns:
        dict: Cleanup result
    """
    try:
        session_service.cleanup_expired_sessions()
        return {"message": "Session cleanup completed"}

    except Exception as e:
        logger.error(f"Error during session cleanup: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error during session cleanup"
        )
