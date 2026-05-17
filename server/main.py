"""
ForgeMind API — main entry point.
Wires all routers, CORS, startup/shutdown lifecycle.
"""

from dotenv import load_dotenv
load_dotenv()  # Load .env BEFORE any other imports that need env vars

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from db.database import init_db
from core.sandbox import create_sandbox, stop_sandbox
from api import capture, episodes, search, resume, webhooks

app = FastAPI(title="ForgeMind API", version="0.1.0")

# CORS — allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(capture.router)
app.include_router(episodes.router)
app.include_router(search.router)
app.include_router(resume.router)
app.include_router(webhooks.router)


@app.on_event("startup")
async def startup():
    """Initialize database and create sandbox on app start."""
    init_db()
    try:
        create_sandbox()
    except Exception as e:
        print(f"Warning: Sandbox creation failed (API key may not be set): {e}")


@app.on_event("shutdown")
async def shutdown():
    """Stop sandbox on app shutdown to save credits."""
    stop_sandbox()


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok", "service": "forgemind"}
