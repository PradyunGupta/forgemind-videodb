# ⚡ ForgeMind — Episodic Memory OS for Developers

> **Git remembers code. ForgeMind remembers context.**

ForgeMind captures your entire development workflow — screen, mic, terminal — and transforms it into searchable, replayable episodic memories. When you open ForgeMind the next morning, it tells you exactly where you left off: *"Yesterday you discovered stale Redis sessions were breaking auth. You had just started looking at the session middleware."*

Built for the [VideoDB Hackathon](https://hackday.videodb.io) · May 16–18, 2026

---

## 🎯 What It Does

| Feature | Description |
|---------|-------------|
| **Live Capture** | Records your screen + mic as you code, debug, and research |
| **Episodic Memory** | Chunks your workday into classified episodes (debugging, research, architecture, coding) |
| **Semantic Search** | Ask "Where did Redis auth fail?" and get timestamped video clips |
| **Resume Context** | Opens with a summary of your last session + replay of the key moment |
| **Visual Indexing** | Gemma 4 31B reads your screen — detects errors, tools, code, commands |
| **Audio Indexing** | Qwen 3.5 27B understands your spoken decisions and questions |
| **Real-time Alerts** | Detects errors on screen as they happen |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     DEVELOPER'S MACHINE                          │
│                                                                  │
│   ┌──────────────┐    ┌──────────────┐                          │
│   │   Screen     │    │  Microphone  │                          │
│   │   Capture    │    │   Audio      │                          │
│   └──────┬───────┘    └──────┬───────┘                          │
│          └──────────┬─────────┘                                  │
│                     │                                            │
│          capture.py (CaptureClient SDK)                          │
└─────────────────────┬────────────────────────────────────────────┘
                      │  Screen + Audio streams
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                     VIDEODB CLOUD                                │
│                                                                  │
│  RTStream (screen) → index_visuals (Gemma 4 31B)                │
│  RTStream (mic)    → index_audio (Qwen 3.5 27B)                 │
│                    → start_transcript (Whisper)                  │
│                                                                  │
│  On stop: export → permanent Video asset → searchable           │
└─────────────────────┬────────────────────────────────────────────┘
                      │  Webhooks + Export URLs
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                     FORGEMIND BACKEND (FastAPI)                  │
│                                                                  │
│  POST /capture/start  → create session + client token           │
│  POST /capture/stop   → export video, index, save episode       │
│  GET  /episodes       → list all episodes                       │
│  GET  /search?q=...   → semantic search across all sessions     │
│  GET  /resume         → "Yesterday you..." summary + replay     │
└─────────────────────┬────────────────────────────────────────────┘
                      │  REST API
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                     FORGEMIND FRONTEND (React)                   │
│                                                                  │
│  ┌─────────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │  Resume Card    │  │  Semantic    │  │  Memory Timeline │   │
│  │  "Yesterday..." │  │  Search Bar  │  │  (episode cards) │   │
│  └─────────────────┘  └──────────────┘  └──────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- A [VideoDB API key](https://console.videodb.io)

### 1. Clone and configure

```bash
git clone https://github.com/PradyunGupta/forgemind-videodb.git
cd forgemind
cp .env.example server/.env
# Edit server/.env and add your VIDEODB_API_KEY
```

### 2. Start the backend

```bash
cd server
python -m venv venv
.\venv\Scripts\activate        # Windows
# source venv/bin/activate     # macOS/Linux

pip install -r requirements.txt
uvicorn main:app --port 8000
```

The server will:
- Initialize the SQLite database
- Create a VideoDB sandbox (medium tier) for AI models
- Start listening on http://localhost:8000

### 3. Start the frontend

```bash
cd app
npm install
npm run dev
```

Open http://localhost:5173

### 4. Start capturing your workflow

```bash
cd capture
pip install -r requirements.txt
python capture.py --user-id your-name --backend http://localhost:8000
```

This will:
- Request screen + mic permissions
- Start streaming to VideoDB
- Show `[recording-started]` when active

### 5. Do your work

Code, debug, browse docs — everything is being captured and indexed in real-time.

### 6. Stop and view your episode

Press **Ctrl+C** in the capture terminal. Wait for "Upload complete" (~45 seconds).

The backend will automatically:
1. Export the recording to a permanent video
2. Index it with Gemma 4 31B (visual understanding)
3. Save the episode to the database

Refresh the frontend to see your episode with a playable video.

---

## 📁 Project Structure

```
forgemind/
├── server/                     # FastAPI backend
│   ├── main.py                 # App entry, routes, lifecycle
│   ├── api/
│   │   ├── capture.py          # Start/stop capture sessions
│   │   ├── episodes.py         # List and replay episodes
│   │   ├── search.py           # Semantic search via VideoDB
│   │   ├── resume.py           # "Yesterday you..." endpoint
│   │   └── webhooks.py         # VideoDB event webhooks
│   ├── core/
│   │   ├── sandbox.py          # GPU sandbox lifecycle
│   │   ├── websocket_handler.py # Real-time indexing pipeline
│   │   └── replay.py           # Video clip composition
│   └── db/
│       ├── database.py         # SQLite schema + CRUD
│       └── models.py           # Dataclasses
├── app/                        # React + Vite frontend
│   └── src/
│       ├── pages/              # Home, Timeline, Search
│       ├── components/         # ResumeCard, EpisodeCard, SearchBar, etc.
│       ├── hooks/              # useCapture, useSearch
│       └── api/index.js        # Backend API client
└── capture/                    # Desktop capture client
    └── capture.py              # CLI tool using VideoDB CaptureClient
```

---

## 🔧 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, FastAPI, SQLite, uvicorn |
| Frontend | React 18, Vite, vanilla CSS |
| Capture | VideoDB CaptureClient SDK (native binary) |
| Visual AI | google/gemma-4-31B-it via VideoDB Sandbox |
| Audio AI | Qwen/Qwen3.5-27B via VideoDB Sandbox |
| Transcription | openai/whisper-large-v3-turbo |
| TTS | k2-fsa/OmniVoice (voice resume card) |
| Search | VideoDB collection.search() (semantic) |
| Video | VideoDB programmable editor (Timeline/Track/Clip) |

---

## 🔑 Environment Variables

```env
VIDEO_DB_API_KEY=           # Your VideoDB API key (from console.videodb.io)
VIDEODB_API_KEY=            # Same key (both formats supported)
DATABASE_URL=sqlite:///./forgemind.db
BACKEND_URL=http://localhost:8000
EPISODE_CHUNK_MINUTES=10
```

---

## 💡 How It Works — Step by Step

1. **Capture starts** → Backend creates a `CaptureSession` on VideoDB, generates a client token
2. **Desktop client streams** → Screen + mic flow to VideoDB as RTStreams (with `store=True` for persistence)
3. **Real-time AI runs** → Gemma 4 indexes visuals every 30s, Qwen indexes audio, Whisper transcribes
4. **User stops capture** → Client flushes upload buffers, notifies backend
5. **Backend exports** → Polls `cap.export()` until video is ready (permanent asset)
6. **Episode saved** → Video ID, player URL, metadata stored in SQLite
7. **Frontend displays** → Resume card, timeline, search — all backed by VideoDB's semantic search

---

## 🎬 Demo Queries

Once you have a few episodes recorded, try searching:

- *"Where did Redis auth fail?"*
- *"What was I doing before lunch?"*
- *"When did websocket reconnect break?"*
- *"Show me Docker setup steps"*

---

## 📝 License

MIT

---

Built with [VideoDB](https://videodb.io) — the perception database for AI.
