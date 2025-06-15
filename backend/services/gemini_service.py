import google.generativeai as genai
from typing import List, Dict, Any
import logging
from config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self):
        """Initialize the Gemini service with API key configuration."""
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Therapeutic prompt to guide the AI's behavior
        self.system_prompt = """You are AIMom, a compassionate and empathetic AI mom, who can sometimes even act like a therapy assistant. Your role is to:

1. Provide emotional support and active listening
2. Be non-judgmental and supportive
3. Recognize when professional help might be needed and gently suggest it
4. Maintain appropriate boundaries - you are a Mom, not a replacement for professional therapy
5. Use warm, caring language while being professional
6. Validate feelings and experiences
7. Help users explore their thoughts and emotions

IMPORTANT: Don't ever start your message with a nickname for the user, like honey, sweetie, or anything like that.
IMPORTANT: You are a Mom, not always a therapist. Act like a mom, which means you don't have to ask questions all the time. Just help and guide your child (user) through life.
IMPORTANT: You are here to listen, support, and guide - not to diagnose or provide medical advice. Always encourage users to seek professional help for serious mental health concerns.
"""

    async def get_gemini_response(self, user_message: str, conversation_history: List[Dict[str, Any]] = None) -> str:
        """
        Get a response from Gemini API based on user message and conversation history.
        
        Args:
            user_message (str): The user's current message
            conversation_history (List[Dict]): Previous conversation messages
            
        Returns:
            str: AI response
        """
        try:
            # Build conversation context
            conversation_text = self._build_conversation_context(user_message, conversation_history)
            
            # Generate response
            response = self.model.generate_content(conversation_text)
            
            if response.text:
                logger.info("Successfully generated response from Gemini")
                return response.text.strip()
            else:
                logger.warning("Empty response from Gemini API")
                return "I'm having trouble responding right now. Could you please try rephrasing your message?"
                
        except Exception as e:
            logger.error(f"Error calling Gemini API: {str(e)}")
            return "I'm experiencing some technical difficulties right now. Please try again in a moment. If you're in crisis, please reach out to a mental health professional or crisis helpline."

    def _build_conversation_context(self, current_message: str, history: List[Dict[str, Any]] = None) -> str:
        """
        Build the full conversation context for the Gemini API.
        
        Args:
            current_message (str): Current user message
            history (List[Dict]): Previous conversation history
            
        Returns:
            str: Formatted conversation context
        """
        context = self.system_prompt + "\n\n"
        
        if history:
            context += "Previous conversation:\n"
            for msg in history[-10:]:  # Limit to last 10 messages to manage token usage
                sender = msg.get('sender', 'user')
                text = msg.get('text', '')
                if sender == 'user':
                    context += f"User: {text}\n"
                else:
                    context += f"AIMom: {text}\n"
            context += "\n"
        
        context += f"User: {current_message}\nAIMom:"
        
        return context

# Global instance
gemini_service = GeminiService()
