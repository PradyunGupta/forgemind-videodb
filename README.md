# ForgeMind — Episodic Memory OS for Developers

Git remembers code. ForgeMind remembers context. ForgeMind captures your development workflow (screen + mic) via VideoDB, chunks it into searchable episodic memories, classifies each episode (debugging, research, architecture, coding), and lets you semantically search your past sessions. When you open ForgeMind in the morning, it greets you with "Yesterday you discovered stale Redis sessions were breaking auth..." — complete with a replay clip and voice narration.

## Quick Start

```bash
# 1. Clone and set up environment
cp .env.example .env
# Fill in your VIDEODB_API_KEY from console.videodb.io

# 2. Backend
cd server
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# 3. Frontend
cd app
npm install
npm run dev

# 4. Capture client (on your dev machine)
cd capture
pip install -r requirements.txt
python capture.py --user-id your-name --backend http://localhost:8000
```

## Architecture

- **server/** — FastAPI backend: capture orchestration, episodic engine, search, resume
- **app/** — React + Vite frontend: timeline, semantic search, resume card
- **capture/** — Desktop capture client using VideoDB SDK

## Tech Stack

- Backend: Python, FastAPI, SQLite, VideoDB SDK (hackathon branch)
- Frontend: React 18, Vite, vanilla CSS
- AI Models (via VideoDB Sandbox): Gemma 4 31B (visual), Qwen 3.5 27B (audio), Whisper (transcription), OmniVoice (TTS)
