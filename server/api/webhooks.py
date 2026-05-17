"""
Webhook routes for VideoDB real-time alerts.
POST /webhooks/error-detected — called when an error is detected on screen.
"""

import uuid
from datetime import datetime

from fastapi import APIRouter, Request

from db.database import save_error_event

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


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
