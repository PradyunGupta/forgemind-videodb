"""
Webhook routes for VideoDB real-time events.
POST /webhooks/videodb — handles all capture session lifecycle events
POST /webhooks/error-detected — called when an error is detected on screen
"""

import uuid
from datetime import datetime

from fastapi import APIRouter, Request, BackgroundTasks

from db.database import save_error_event

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/videodb")
async def videodb_webhook(request: Request, background_tasks: BackgroundTasks):
    """Handle VideoDB capture session lifecycle webhooks."""
    payload = await request.json()
    event = payload.get("event", "")
    session_id = payload.get("capture_session_id", "")
    
    print(f"[Webhook] {event} for session {session_id}")
    
    if event == "capture_session.active":
        # Capture started — RTStreams are now available
        # Start AI indexing in background
        rtstreams = payload.get("data", {}).get("rtstreams", [])
        print(f"  RTStreams available: {[r.get('name') for r in rtstreams]}")
    
    elif event == "capture_session.exported":
        # Export complete — video is ready
        video_id = payload.get("data", {}).get("exported_video_id")
        print(f"  Exported video: {video_id}")
    
    elif event == "capture_session.stopped":
        print(f"  Session stopped, export will follow")
    
    elif event == "capture_session.failed":
        print(f"  Session FAILED: {payload.get('data', {})}")
    
    return {"status": "received"}


@router.post("/error-detected")
async def error_detected(request: Request):
    """Called by VideoDB when an error is detected on the developer's screen."""
    payload = await request.json()
    
    save_error_event({
        "id": str(uuid.uuid4()),
        "episode_id": payload.get("episode_id"),
        "timestamp": payload.get("timestamp", datetime.now().timestamp()),
        "description": payload.get("description", "Error detected on screen"),
        "rtstream_id": payload.get("rtstream_id"),
    })
    
    return {"status": "received"}
