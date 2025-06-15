# AIMom - AI Therapy Assistant

AIMom is a compassionate AI-powered therapy assistant and mother designed to provide accessible, empathetic, and confidential conversational support for mental wellness, parenting, social good, and more.

## Features

- **24/7 Availability**: Always available when you need support
- **Empathetic Conversations**: Uses Google Gemini AI for understanding and compassionate responses
- **Privacy-Focused**: No user data storage, conversations are session-based
- **Responsive Design**: Works seamlessly on desktop, tablet, and mobile
- **Professional UI**: Clean, modern interface designed for comfort and ease of use

## Tech Stack

### Backend
- **Python 3.9+** with FastAPI
- **Google Gemini API** for AI conversations
- **Uvicorn** ASGI server
- **Pydantic** for data validation

### Frontend
- **React 18** with modern hooks
- **Axios** for API communication
- **CSS3** with responsive design
- **Modern UI/UX** with smooth animations

### Deployment
- **Render.com** (free tier)
- **Git/GitHub** for version control

## Prerequisites

- **Node.js** 16+ and npm
- **Python** 3.9+
- **Google Gemini API Key** (free tier available)

## Getting Started

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd AIMom
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
copy .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install
```

### 4. Get Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a free API key
3. Add it to your `.env` file:
   ```
   GEMINI_API_KEY=your_api_key_here
   ```

### 5. Run the Application

**Start Backend (Terminal 1):**
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Start Frontend (Terminal 2):**
```bash
cd frontend
npm start
```

The application will be available at:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Project Structure

```
AIMom/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration settings
│   ├── requirements.txt     # Python dependencies
│   ├── models/
│   │   └── schemas.py       # Pydantic models
│   ├── routes/
│   │   └── chat.py          # Chat API endpoints
│   └── services/
│       └── gemini_service.py # Gemini AI integration
├── frontend/
│   ├── public/
│   │   ├── index.html
│   │   └── manifest.json
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatInterface.js
│   │   │   ├── ChatInterface.css
│   │   │   ├── MessageBubble.js
│   │   │   └── MessageBubble.css
│   │   ├── services/
│   │   │   └── api.js        # API communication
│   │   ├── App.js
│   │   ├── App.css
│   │   ├── index.js
│   │   └── index.css
│   └── package.json
└── README.md
```

## API Endpoints

- `GET /` - Health check and API information
- `POST /api/chat` - Send message to AI assistant
- `POST /api/new-session` - Start new conversation
- `GET /api/history` - Get conversation history
- `GET /health` - Health check endpoint

## UI Features

- **Responsive Design**: Adapts to all screen sizes
- **Real-time Typing Indicators**: Shows when AI is processing
- **Smooth Animations**: Elegant transitions and hover effects
- **Error Handling**: User-friendly error messages
- **Accessibility**: Proper ARIA labels and keyboard navigation

## Deployment

### Deploy to Render.com

1. **Backend Deployment:**
   - Create new "Web Service" on Render
   - Connect your GitHub repository
   - Set build command: `pip install -r requirements.txt`
   - Set start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Add environment variable: `GEMINI_API_KEY`

2. **Frontend Deployment:**
   - Create new "Static Site" on Render
   - Connect your GitHub repository
   - Set build command: `npm run build`
   - Set publish directory: `build`
   - Update API URL in frontend to your backend URL

## Security & Privacy

- API keys are stored securely as environment variables
- No user data is permanently stored
- CORS is properly configured
- Input validation on all endpoints
- Rate limiting ready for production

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Important Notes

- This is a supportive tool, not a replacement for professional therapy
- Users are encouraged to seek professional help for serious mental health concerns
- The AI is designed to be supportive but has limitations
- Always include crisis helpline information in your deployment

## License

This project is licensed under the MIT License.

## Support

If you encounter issues:
1. Check the API key is correctly set
2. Ensure all dependencies are installed
3. Check the browser console for errors
4. Verify the backend is running on port 8000

For deployment issues, check Render's logs and ensure environment variables are set correctly.
