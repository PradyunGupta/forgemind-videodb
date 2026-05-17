"""
Capture session management routes.
POST /capture/start — create a CaptureSession, return client token
POST /capture/stop — stop capture, finalize episode
"""

import os
import uuid
from datetime import datetime

from fastapi import APIRouter, BackgroundTasks
from videodb import connect, RTStreamChannelType

from core.websocket_handler import start_indexing
from core.episodic_engine import finalize_episode
from db.database import save_episode

router = APIRouter(prefix="/capture", tags=["capture"])


# NOTE: This function calls the VideoDB SDK to create a CaptureSession and generate a client token
@router.post("/start")
async def start_capture(user_id: str, background_tasks: BackgroundTasks):
    """Create a CaptureSession and return a client token for the desktop app."""
    conn = connect()
    
    cap = conn.create_capture_session(
        end_user_id=user_id,
        callback_url=f"{os.getenv('BACKEND_URL', 'http://localhost:8000')}/webhooks/capture",
        metadata={
            "app": "forgemind",
            "user_id": user_id,
            "session_start": datetime.now().isoformat(),
        },
    )
    
    token = conn.generate_client_token(expires_in=3600)
    
    # Start indexing in the background
    background_tasks.add_task(start_indexing, cap.id, user_id)
    
    return {
        "session_id": cap.id,
        "client_token": token,
    }


# NOTE: This function calls the VideoDB SDK to stop capture and finalize the episode
@router.post("/stop")
async def stop_capture(session_id: str, user_id: str):
    """Stop the capture session and finalize the episode."""
    conn = connect()
    cap = conn.get_capture_session(session_id)
    
    # Get RTStream info before stopping
    screen_streams = cap.get_rtstream(RTStreamChannelType.screen)
    screen_stream = screen_streams[0] if screen_streams else None
    
    cap.stop()
    
    # Finalize the episode
    if screen_stream:
        now = datetime.now().timestamp()
        chunk_minutes = int(os.getenv("EPISODE_CHUNK_MINUTES", "10"))
        start_time = now - (chunk_minutes * 60)
        
        episode = await finalize_episode(
            rtstream_id=screen_stream.id,
            start_time=start_time,
            end_time=now,
            user_id=user_id,
            session_id=session_id,
        )
        save_episode(episode)
        return {"status": "stopped", "episode_id": episode["id"]}
    
    return {"status": "stopped", "episode_id": None}
