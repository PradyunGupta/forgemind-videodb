"""
Episodic Memory Engine.
Converts time windows of live capture into permanent, indexed, classified episodes.
"""

import os
import uuid
import json
from datetime import datetime

import anthropic
from videodb import connect

from core.sandbox import get_sandbox_id
from db.database import get_db


# NOTE: This function calls the VideoDB SDK to upload clips and index scenes
async def finalize_episode(
    rtstream_id: str,
    start_time: float,
    end_time: float,
    user_id: str,
    session_id: str,
) -> dict:
    """
    Convert a time window of an RTStream into a permanent Video episode.
    Uploads the clip, indexes it with Gemma 4 31B, then classifies with Claude.
    """
    conn = connect()
    sandbox_id = get_sandbox_id()
    coll = conn.get_collection()
    
    # Generate a stream URL for this time window
    rtstream = coll.get_rtstream(rtstream_id)
    clip_url = rtstream.generate_stream(start=start_time, end=end_time)
    
    # Upload as a permanent Video asset
    video = coll.upload(url=clip_url, name=f"session_{user_id}_{int(start_time)}")
    
    # Index scenes with developer-context prompt
    video.index_scenes(
        prompt="""
        This is a recording of a software developer's screen. For each scene:
        - Identify the primary tool (VSCode, terminal, Chrome, Slack, Figma, etc.)
        - Note any code being written (language, file type, function names)
        - Flag any errors, exceptions, or test failures
        - Note any terminal commands and their output
        - Describe what changed between frames
        """,
        model_name="google/gemma-4-31B-it",
        sandbox_id=sandbox_id,
    )
    
    # Index spoken words
    video.index_spoken_words()
    
    # Gather transcript chunks for this session window
    db = get_db()
    rows = db.execute(
        "SELECT text FROM transcript_chunks WHERE session_id = ? AND timestamp BETWEEN ? AND ? ORDER BY timestamp",
        (session_id, start_time, end_time)
    ).fetchall()
    transcript_text = " ".join(r["text"] for r in rows)
    
    # Classify and summarize with Claude
    episode_data = await _classify_and_summarize(transcript_text, user_id)
    
    # Build the stream URL for replay
    stream_url = video.generate_stream()
    
    episode = {
        "id": str(uuid.uuid4()),
        "user_id": user_id,
        "video_id": video.id,
        "episode_type": episode_data.get("episode_type", "coding"),
        "title": episode_data.get("title", "Untitled Session"),
        "summary": episode_data.get("summary", ""),
        "key_moments": episode_data.get("key_moments", []),
        "technologies": episode_data.get("technologies", []),
        "errors": episode_data.get("errors", []),
        "start_time": start_time,
        "end_time": end_time,
        "stream_url": stream_url,
        "key_moment_start": episode_data.get("key_moment_start", start_time),
        "key_moment_end": episode_data.get("key_moment_end", end_time),
        "created_at": datetime.now().isoformat(),
    }
    
    return episode


async def _classify_and_summarize(transcript: str, user_id: str) -> dict:
    """Use Claude to classify episode type and generate structured summary."""
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY", ""))
    
    prompt = f"""You are analyzing a developer's work session. Based on the transcript below, produce a JSON object with:
- "episode_type": one of "debugging", "research", "architecture", "coding"
- "title": a short descriptive title (max 10 words)
- "summary": 2-3 sentence summary of what happened
- "key_moments": array of strings describing important moments
- "technologies": array of technology/tool names mentioned
- "errors": array of error descriptions encountered (empty if none)
- "continuation": one sentence describing what the developer should pick up next

Transcript:
{transcript[:4000]}

Respond with ONLY valid JSON, no markdown fences."""

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text
        return json.loads(text)
    except Exception as e:
        print(f"Claude classification error: {e}")
        return {
            "episode_type": "coding",
            "title": "Work Session",
            "summary": "A development session was recorded.",
            "key_moments": [],
            "technologies": [],
            "errors": [],
        }
