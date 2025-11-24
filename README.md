# SpeakGenie - AI English Tutor

> **Real-time voice-based English learning platform for children aged 6-16**  
> Developed by **Ishan Rahul Surdi**

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)](https://flask.palletsprojects.com/)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-orange.svg)](https://openai.com/)

---

## Overview

SpeakGenie is an AI-powered conversational English tutor combining speech recognition, natural language processing, and text-to-speech synthesis. The application provides two learning modes:

1. **Free Chat** - Unrestricted AI conversation for general English practice
2. **Roleplay** - Structured scenario-based dialogues for real-world situations

**Key Features:**
- Voice input via Web Speech API (STT)
- AI responses powered by OpenAI GPT-4o-mini
- Multi-language TTS with automatic translation
- Gamification (XP, levels, streaks)
- Child-safe content filtering

---

## Tech Stack

**Backend:**
- Flask 3.0.0 (Python web framework)
- OpenAI API (GPT-4o-mini for chat, translation)
- gTTS (Google Text-to-Speech)
- Flask-CORS

**Frontend:**
- HTML5 + Vanilla JavaScript
- Tailwind CSS (utility-first styling)
- Web Speech API (browser STT)
- Lucide Icons

---

## Quick Start

### Prerequisites
```bash
- Python 3.13
- OpenAI API Key
- Modern browser (Chrome/Edge recommended)
```

### Installation

```powershell
# Clone/navigate to project
cd VoiceAgent

# Install dependencies
pip install -r requirements.txt

# Configure environment
echo "OPENAI_API_KEY=your-key-here" > .env

# Run server
python app.py
```

Server starts at `http://localhost:5000`

---

## Architecture

### System Flow
```
User Voice Input → Web Speech API → Flask Backend → OpenAI GPT-4o-mini
                                                           ↓
Browser Audio ← gTTS/Translation ← JSON Response ← AI Response
```

### API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `GET /` | GET | Serve frontend |
| `POST /api/chat` | POST | Process chat messages |
| `POST /api/text-to-speech` | POST | Generate multilingual audio |
| `POST /api/roleplay` | POST | Handle roleplay dialogues |
| `GET /api/scenarios` | GET | List available scenarios |
| `GET /api/health` | GET | Health check |

### Request/Response Schema

**Chat Request:**
```json
{
  "message": "What is a noun?",
  "conversationHistory": [...],
  "userAge": 10
}
```

**Chat Response:**
```json
{
  "success": true,
  "response": "A noun is a naming word! 📚"
}
```

**TTS Request:**
```json
{
  "text": "Hello, how are you?",
  "language": "hi"
}
```

**TTS Response:** Binary audio/mp3

---

## Features

### 1. Roleplay Scenarios
Six pre-built conversational contexts:
- School (introductions, subjects)
- Store (shopping, transactions)
- Home (family, chores)
- Restaurant (ordering, dining)
- Doctor (symptoms, health)
- Library (books, reading)

Each scenario validates user responses against expected patterns and provides contextual hints.

### 2. Multi-language Support
Supports playback in 10+ languages via OpenAI translation + gTTS:
- English, Hindi, Marathi, Gujarati
- Tamil, Telugu, Bengali, Kannada
- Malayalam, Punjabi

Translation pipeline: `EN text → GPT-4o-mini → Target lang → gTTS → MP3`

### 3. Gamification
- **XP System**: Points for responses (10 chat, 25 roleplay)
- **Levels**: Progressive leveling (100 XP per level)
- **Streaks**: Consecutive correct answers
- **Stars**: Visual achievement tracking

---

## Configuration

### Environment Variables
```bash
OPENAI_API_KEY=sk-proj-...  # Required
```

### OpenAI Model Config
```python
model='gpt-4o-mini'
max_tokens=200
temperature=0.7
```

### Language Codes (gTTS)
```python
LANGUAGE_CODES = {
    'en': 'en', 'hi': 'hi', 'mr': 'mr',
    'gu': 'gu', 'ta': 'ta', 'te': 'te',
    'bn': 'bn', 'kn': 'kn', 'ml': 'ml', 'pa': 'pa'
}
```

---

## Project Structure

```
VoiceAgent/
├── app.py                # Flask backend (362 lines)
├── index.html           # Frontend (679 lines)
├── requirements.txt     # Python dependencies
├── .env                 # Environment config
└── README.md           # Documentation
```

**Code Stats:**
- Backend: Pure Flask, no ORM
- Frontend: Zero frameworks, vanilla JS
- Total: ~1,041 lines (excluding comments)

---

## Deployment Considerations

### Production Readiness
- [ ] Use production WSGI server (Gunicorn/uWSGI)
- [ ] Implement rate limiting
- [ ] Add Redis for session management
- [ ] Set up SSL/HTTPS
- [ ] Environment-based configs
- [ ] Logging & monitoring
- [ ] Error tracking (Sentry)

### Scalability
- Current: Single-threaded Flask dev server
- Recommended: Nginx + Gunicorn workers
- Database: Add PostgreSQL for user persistence
- Caching: Redis for conversation history

---

## Performance

**Latency Breakdown:**
- Speech Recognition: <500ms (browser)
- OpenAI API Call: 1-2s (varies)
- TTS Generation: 500ms-1s
- **Total Response Time**: ~2-3s

**Optimization Opportunities:**
- Cache translated phrases
- Pre-generate common TTS responses
- Use streaming for longer responses

---

## Security

**Implemented:**
- CORS restrictions
- Environment variable secrets
- Child-safe content prompts
- No data persistence (privacy)

**Recommended:**
- API key rotation
- Rate limiting per IP
- Input sanitization
- HTTPS enforcement

---

## Known Limitations

- Web Speech API requires Chrome/Edge/Safari
- OpenAI API costs scale with usage
- No offline mode
- Browser-dependent TTS quality for Indian languages
- No user authentication/persistence

---

## License

Educational project  
Developed by **Ishan Rahul Surdi | 2025
