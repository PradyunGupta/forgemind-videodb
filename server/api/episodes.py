"""
Episode listing and detail routes.
GET /episodes — list episodes for a user
GET /episodes/:id — get single episode
GET /episodes/:id/replay — get replay stream URL
"""

from fastapi import APIRouter, HTTPException

from db.database import get_episodes, get_episode

router = APIRouter(prefix="/episodes", tags=["episodes"])


@router.get("")
async def list_episodes(user_id: str, limit: int = 20):
    """List episodes for a user, most recent first."""
    episodes = get_episodes(user_id, limit=limit)
    return {"episodes": episodes}


@router.get("/{episode_id}")
async def get_episode_detail(episode_id: str):
    """Get a single episode by ID."""
    episode = get_episode(episode_id)
    if not episode:
        raise HTTPException(status_code=404, detail="Episode not found")
    return episode


@router.get("/{episode_id}/replay")
async def get_episode_replay(episode_id: str):
    """Get a playable replay URL for an episode."""
    episode = get_episode(episode_id)
    if not episode:
        raise HTTPException(status_code=404, detail="Episode not found")
    
    # Use the stored stream_url directly
    stream_url = episode.get("stream_url")
    
    # If we have a video_id, try to generate a fresh URL
    if not stream_url and episode.get("video_id"):
        try:
            from videodb import connect
            conn = connect()
            coll = conn.get_collection()
            video = coll.get_video(episode["video_id"])
            stream_url = video.generate_stream()
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to generate replay: {str(e)}")
    
    if not stream_url:
        raise HTTPException(status_code=404, detail="No stream URL available for this episode")
    
    return {"stream_url": stream_url}
