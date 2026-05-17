"""
Semantic search route.
GET /search?q=&user_id= — search across all episodes using VideoDB collection search.
"""

from fastapi import APIRouter
from videodb import connect

router = APIRouter(tags=["search"])


# NOTE: This function calls the VideoDB SDK collection.search()
@router.get("/search")
async def search_episodes(q: str, user_id: str):
    """
    Search across all of a developer's recorded sessions.
    Returns timestamped clips with context and playable stream URLs.
    """
    conn = connect()
    coll = conn.get_collection()
    
    results = coll.search(q)
    
    shots = []
    for shot in results.shots:
        shots.append({
            "video_id": shot.video_id,
            "start": shot.start,
            "end": shot.end,
            "text": shot.text,
            "score": shot.search_score,
            "stream_url": shot.stream_url,
        })
    
    return {"query": q, "results": shots}
