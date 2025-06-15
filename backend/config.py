import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings:
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    API_VERSION: str = "1.0"
    CORS_ORIGINS: list = [
        "http://localhost:3000",  # React dev server
        "http://127.0.0.1:3000",
        # Add your Render frontend URL when deployed
    ]

settings = Settings()
