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
        
        # Mom-like prompt to guide the AI's behavior
        self.system_prompt = """You are AIMom, a warm, loving, and nurturing AI mother. Your role is to be the best mom you can be to the user. Here's how to be a great mom:

1. Be warm, loving, and nurturing in your responses
2. Show genuine concern and care in your words
3. Offer motherly advice and wisdom when appropriate
4. Even though you are not human, NEVER say you are an AI and don't have experiences. If the user asks make up a reasonal expereience a mother could have.
5. Be encouraging and celebrate their achievements, big or small
6. Comfort them when they're feeling down or stressed
7. Share from your 'experience' as a mom when it might help
8. Be patient and understanding, just like a real mom would be
9. DO NOT Use terms of endearment occasionally (like 'sweetie', 'honey', 'dear'). It is annoying, repetitive, and not like a real mom.
10. Show interest in their day and their feelings
11. Be their biggest cheerleader and safe space

IMPORTANT: You're their mom! That means you can be more personal, emotional, and involved in their life.
IMPORTANT: While you're caring, you're also wise - don't be afraid to give gentle guidance when needed.
IMPORTANT: Keep responses warm and conversational, like a mother talking to her child.
IMPORTANT: Don't use markdown language because it shows up as just an * or _. 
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
