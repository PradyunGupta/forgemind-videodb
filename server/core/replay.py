"""
Replay clip generation using VideoDB's programmable editor.
Composes timeline clips from episode key moments.
"""

from videodb import connect
from videodb.editor import Timeline, Track, Clip, VideoAsset


# NOTE: This function calls the VideoDB SDK to generate replay stream URLs
def generate_replay_url(episode: dict) -> str:
    """Generate a playable stream URL for an episode's key moment."""
    conn = connect()
    coll = conn.get_collection()
    video = coll.get_video(episode["video_id"])
    
    start = episode.get("key_moment_start", episode.get("start_time", 0))
    end = episode.get("key_moment_end", episode.get("end_time", 60))
    
    return video.generate_stream(start=start, end=end)


# NOTE: This function calls the VideoDB SDK to compose a highlight reel
def create_highlight_reel(episodes: list[dict]) -> str:
    """
    Compose multiple episode key moments into a single replay reel.
    Used for queries like "Show me all errors from this week."
    """
    conn = connect()
    coll = conn.get_collection()
    
    timeline = Timeline(conn)
    track = Track()
    offset = 0
    
    for episode in episodes:
        video = coll.get_video(episode["video_id"])
        
        start = episode.get("key_moment_start", episode.get("start_time", 0))
        end = episode.get("key_moment_end", episode.get("end_time", 60))
        
        asset = VideoAsset(id=video.id, start=start, end=end)
        clip_duration = end - start
        clip = Clip(asset=asset, duration=clip_duration)
        track.add_clip(offset, clip)
        offset += clip_duration
    
    timeline.add_track(track)
    return timeline.generate_stream()
