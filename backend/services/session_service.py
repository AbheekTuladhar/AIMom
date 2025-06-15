import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import logging
from config import settings

logger = logging.getLogger(__name__)

class SessionService:
    """Service for managing user sessions and conversation history"""

    def __init__(self):
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.redis_client = None

        # Try to initialize Redis if available
        try:
            import redis
            self.redis_client = redis.Redis(
                host=settings.REDIS_HOST if hasattr(settings, 'REDIS_HOST') else 'localhost',
                port=settings.REDIS_PORT if hasattr(settings, 'REDIS_PORT') else 6379,
                decode_responses=True
            )
            # Test connection
            self.redis_client.ping()
            logger.info("Redis connection established")
        except Exception as e:
            logger.warning(f"Redis not available, using in-memory storage: {e}")
            self.redis_client = None

    def create_session(self) -> str:
        """Create a new session and return session ID"""
        session_id = str(uuid.uuid4())
        session_data = {
            "id": session_id,
            "created_at": datetime.now().isoformat(),
            "last_activity": datetime.now().isoformat(),
            "messages": []
        }

        self._store_session(session_id, session_data)
        logger.info(f"Created new session: {session_id}")
        return session_id

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session data by ID"""
        if self.redis_client:
            try:
                data = self.redis_client.get(f"session:{session_id}")
                if data:
                    return json.loads(data)
            except Exception as e:
                logger.error(f"Redis error: {e}")
                return None
        else:
            return self.sessions.get(session_id)

        return None

    def update_session_activity(self, session_id: str):
        """Update last activity timestamp for session"""
        session = self.get_session(session_id)
        if session:
            session["last_activity"] = datetime.now().isoformat()
            self._store_session(session_id, session)

    def add_message_to_session(self, session_id: str, sender: str, text: str):
        """Add a message to the session"""
        session = self.get_session(session_id)
        if not session:
            logger.warning(f"Session {session_id} not found")
            return False

        message = {
            "sender": sender,
            "text": text,
            "timestamp": datetime.now().isoformat()
        }

        session["messages"].append(message)
        session["last_activity"] = datetime.now().isoformat()

        # Limit conversation length
        if len(session["messages"]) > settings.MAX_CONVERSATION_LENGTH:
            # Keep the most recent messages
            session["messages"] = session["messages"][-settings.MAX_CONVERSATION_LENGTH:]

        self._store_session(session_id, session)
        return True

    def get_conversation_history(self, session_id: str) -> List[Dict[str, Any]]:
        """Get conversation history for a session"""
        session = self.get_session(session_id)
        if session:
            return session.get("messages", [])
        return []

    def clear_session(self, session_id: str) -> bool:
        """Clear/delete a session"""
        if self.redis_client:
            try:
                result = self.redis_client.delete(f"session:{session_id}")
                return result > 0
            except Exception as e:
                logger.error(f"Redis error: {e}")
                return False
        else:
            if session_id in self.sessions:
                del self.sessions[session_id]
                return True
            return False

    def cleanup_expired_sessions(self):
        """Clean up expired sessions"""
        cutoff_time = datetime.now() - timedelta(minutes=settings.SESSION_TIMEOUT_MINUTES)
        expired_sessions = []

        if self.redis_client:
            try:
                # For Redis, we'd need to implement this with TTL
                # This is a simplified version
                pass
            except Exception as e:
                logger.error(f"Redis cleanup error: {e}")
        else:
            # In-memory cleanup
            for session_id, session_data in self.sessions.items():
                last_activity = datetime.fromisoformat(session_data["last_activity"])
                if last_activity < cutoff_time:
                    expired_sessions.append(session_id)

            for session_id in expired_sessions:
                del self.sessions[session_id]
                logger.info(f"Cleaned up expired session: {session_id}")

    def _store_session(self, session_id: str, session_data: Dict[str, Any]):
        """Store session data"""
        if self.redis_client:
            try:
                self.redis_client.setex(
                    f"session:{session_id}",
                    timedelta(minutes=settings.SESSION_TIMEOUT_MINUTES),
                    json.dumps(session_data)
                )
            except Exception as e:
                logger.error(f"Redis store error: {e}")
                # Fall back to in-memory
                self.sessions[session_id] = session_data
        else:
            self.sessions[session_id] = session_data

# Global session service instance
session_service = SessionService()
