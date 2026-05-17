"""
Resume context route.
GET /resume?user_id= — returns latest episode summary + replay URL + voice narration.
"""

from fastapi import APIRouter
from videodb import connect

from db.database import get_latest_episode
from core.sandbox import get_sandbox_id

router = APIRouter(tags=["resume"])


@router.get("/resume")
async def get_resume(user_id: str):
    """
    Called when a developer opens ForgeMind.
    Returns the 'Yesterday you...' context with replay clip and voice narration.
    """
    latest = get_latest_episode(user_id)
    
    if not latest:
        return {"message": "No previous sessions found. Start capturing to begin."}
    
    # Use the stream_url stored in the episode directly
    replay_url = latest.get("stream_url")
    
    # If we have a video_id, try to generate a fresh stream URL
    if not replay_url and latest.get("video_id"):
        try:
            conn = connect()
            coll = conn.get_collection()
            video = coll.get_video(latest["video_id"])
            replay_url = video.generate_stream()
        except Exception as e:
            print(f"Error generating replay URL: {e}")
    
    # Skip voice generation for now — it's slow and not critical for demo
    voice_url = None
    
    return {
        "title": latest.get("title"),
        "summary": latest.get("summary"),
        "episode_type": latest.get("episode_type"),
        "technologies": latest.get("technologies", []),
        "replay_url": replay_url,
        "voice_url": voice_url,
        "last_active": latest.get("end_time"),
    }
