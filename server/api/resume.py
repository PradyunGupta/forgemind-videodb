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
    
    # Generate replay URL for the key moment
    replay_url = None
    if latest.get("video_id"):
        try:
            conn = connect()
            coll = conn.get_collection()
            video = coll.get_video(latest["video_id"])
            start = latest.get("key_moment_start", latest.get("start_time", 0))
            end = latest.get("key_moment_end", latest.get("end_time", 60))
            replay_url = video.generate_stream(start=start, end=end)
        except Exception as e:
            print(f"Error generating replay URL: {e}")
    
    # Generate voice narration
    voice_url = None
    if latest.get("summary"):
        voice_url = await _generate_voice_resume(latest["summary"])
    
    return {
        "title": latest.get("title"),
        "summary": latest.get("summary"),
        "episode_type": latest.get("episode_type"),
        "technologies": latest.get("technologies", []),
        "replay_url": replay_url,
        "voice_url": voice_url,
        "last_active": latest.get("end_time"),
    }


# NOTE: This function calls the VideoDB SDK to generate TTS voice narration
async def _generate_voice_resume(narrative: str) -> str | None:
    """Convert the 'Yesterday you...' text into spoken audio via OmniVoice."""
    try:
        conn = connect()
        coll = conn.get_collection()
        sandbox_id = get_sandbox_id()
        
        job = coll.generate_voice(
            text=narrative,
            model_name="k2-fsa/OmniVoice",
            sandbox_id=sandbox_id,
            config={
                "instructions": "calm, focused male voice, like a thoughtful senior developer"
            },
        )
        audio = job.wait(timeout=900, interval=5)
        return audio.generate_url()
    except Exception as e:
        print(f"Voice generation error: {e}")
        return None
