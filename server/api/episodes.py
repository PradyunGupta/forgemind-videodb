"""
Episode listing and detail routes.
GET /episodes — list episodes for a user
GET /episodes/:id — get single episode
GET /episodes/:id/replay — get replay stream URL
"""

from fastapi import APIRouter, HTTPException

from db.database import get_episodes, get_episode
from core.replay import generate_replay_url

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


# NOTE: This function calls the VideoDB SDK via generate_replay_url
@router.get("/{episode_id}/replay")
async def get_episode_replay(episode_id: str):
    """Get a playable replay URL for an episode's key moment."""
    episode = get_episode(episode_id)
    if not episode:
        raise HTTPException(status_code=404, detail="Episode not found")
    
    try:
        url = generate_replay_url(episode)
        return {"stream_url": url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate replay: {str(e)}")
