"""
Capture session management routes.
POST /capture/start — create a CaptureSession, return client token
POST /capture/stop — poll export until complete, save episode
"""

import os
import uuid
import time
from datetime import datetime

from fastapi import APIRouter, BackgroundTasks
from videodb import connect, RTStreamChannelType

from core.websocket_handler import start_indexing
from core.sandbox import get_sandbox_id
from db.database import save_episode

router = APIRouter(prefix="/capture", tags=["capture"])


# NOTE: This function calls the VideoDB SDK to create a CaptureSession and generate a client token
@router.post("/start")
async def start_capture(user_id: str, background_tasks: BackgroundTasks):
    """Create a CaptureSession and return a client token for the desktop app."""
    conn = connect()
    
    cap = conn.create_capture_session(
        end_user_id=user_id,
        callback_url=f"{os.getenv('BACKEND_URL', 'http://localhost:8000')}/webhooks/videodb",
        metadata={
            "app": "forgemind",
            "user_id": user_id,
            "session_start": datetime.now().isoformat(),
        },
    )
    
    token = conn.generate_client_token(expires_in=3600)
    
    # Start indexing in the background (waits for rtstreams to appear)
    background_tasks.add_task(start_indexing, cap.id, user_id)
    
    return {
        "session_id": cap.id,
        "client_token": token,
    }


# NOTE: This function calls the VideoDB SDK to export the capture and save the episode
@router.post("/stop")
async def stop_capture(session_id: str, user_id: str, background_tasks: BackgroundTasks):
    """Kick off export polling in background. Returns immediately."""
    background_tasks.add_task(_finalize_capture, session_id, user_id)
    return {"status": "stopping", "message": "Processing started. Episode will appear shortly."}


async def _finalize_capture(session_id: str, user_id: str):
    """
    Poll cap.export() until the video is ready, then save the episode.
    Per docs: export_status goes from 'exporting' → 'exported' with video_id, stream_url, player_url.
    """
    try:
        conn = connect()
        cap = conn.get_capture_session(session_id)
        
        print(f"[Finalize] Starting export poll for session {session_id}")
        print(f"[Finalize] Session status: {cap.status}")
        
        # Poll export until complete
        video_id = None
        stream_url = None
        player_url = None
        
        for attempt in range(120):  # Up to 20 minutes
            try:
                # Call export — this triggers export if not started, or returns status
                result = cap.export()
                export_status = result.get("export_status")
                
                if export_status == "exported":
                    video_id = result.get("video_id")
                    stream_url = result.get("stream_url")
                    player_url = result.get("player_url")
                    print(f"[Finalize] Export complete!")
                    print(f"  video_id: {video_id}")
                    print(f"  stream_url: {stream_url}")
                    print(f"  player_url: {player_url}")
                    break
                elif export_status == "exporting":
                    if attempt % 6 == 0:
                        print(f"[Finalize] Exporting... (attempt {attempt + 1})")
                    time.sleep(10)
                elif export_status == "failed":
                    print(f"[Finalize] Export FAILED for session {session_id}")
                    return
                else:
                    if attempt % 6 == 0:
                        print(f"[Finalize] Status: {export_status} (attempt {attempt + 1})")
                    time.sleep(10)
                    
            except Exception as e:
                error_msg = str(e)
                if "not completed" in error_msg:
                    # Recording upload still in progress
                    if attempt % 6 == 0:
                        print(f"[Finalize] Upload still processing... (attempt {attempt + 1})")
                    time.sleep(10)
                else:
                    print(f"[Finalize] Error: {e}")
                    time.sleep(10)
        
        # Use player_url for the frontend (embeddable)
        final_url = player_url or stream_url
        
        if not final_url:
            print(f"[Finalize] No playable URL obtained for session {session_id}")
            return
        
        # Index with Gemma 4 if we have a video_id and sandbox
        sandbox_id = get_sandbox_id()
        if video_id and sandbox_id:
            try:
                coll = conn.get_collection()
                video = coll.get_video(video_id)
                
                # NOTE: This calls VideoDB SDK to index scenes with Gemma 4
                video.index_scenes(
                    prompt="""
                    This is a recording of a software developer's screen. For each scene:
                    - Identify the primary tool (VSCode, terminal, browser, etc.)
                    - Note any code being written (language, file type, function names)
                    - Flag any errors, exceptions, or test failures
                    - Note any terminal commands and their output
                    """,
                    model_name="google/gemma-4-31B-it",
                    sandbox_id=sandbox_id,
                )
                print(f"[Finalize] Scene indexing started for video {video_id}")
            except Exception as e:
                print(f"[Finalize] Scene indexing failed (non-critical): {e}")
        
        # Save episode to database
        episode = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "video_id": video_id,
            "episode_type": "coding",
            "title": f"Dev Session — {datetime.now().strftime('%b %d, %I:%M %p')}",
            "summary": "Development session captured and indexed.",
            "key_moments": [],
            "technologies": [],
            "errors": [],
            "start_time": 0,
            "end_time": 300,
            "stream_url": final_url,
            "key_moment_start": 0,
            "key_moment_end": 60,
            "created_at": datetime.now().isoformat(),
        }
        
        save_episode(episode)
        print(f"[Finalize] Episode saved: {episode['id']} for user {user_id}")
        
    except Exception as e:
        print(f"[Finalize] Error for session {session_id}: {e}")
        import traceback
        traceback.print_exc()
