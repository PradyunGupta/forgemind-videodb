"""
WebSocket handler for real-time VideoDB events.
Listens for transcript, scene_index, audio_index, and alert channels.
"""

import asyncio
import time
import uuid
from videodb import connect, RTStreamChannelType

from db.database import save_transcript_chunk, save_error_event
from core.sandbox import get_sandbox_id


# NOTE: This function calls the VideoDB SDK to connect via WebSocket and index streams
async def start_indexing(session_id: str, user_id: str):
    """
    Attach AI indexes to the live capture streams and listen for events.
    Called as a background task after capture starts.
    
    Waits for the capture session to have rtstreams (they appear after cap.start()
    is called from the desktop client).
    """
    conn = connect()
    
    # Wait for rtstreams to appear (desktop client needs to call cap.start() first)
    cap = None
    screen_streams = []
    audio_streams = []
    
    for attempt in range(60):  # Wait up to 5 minutes
        cap = conn.get_capture_session(session_id)
        screen_streams = cap.get_rtstream(RTStreamChannelType.screen)
        audio_streams = cap.get_rtstream(RTStreamChannelType.mic)
        
        if screen_streams or audio_streams:
            break
        
        await asyncio.sleep(5)
    
    if not screen_streams and not audio_streams:
        print(f"No rtstreams found for session {session_id} after waiting. Capture client may not have started.")
        return
    
    screen_stream = screen_streams[0] if screen_streams else None
    audio_stream = audio_streams[0] if audio_streams else None
    
    sandbox_id = get_sandbox_id()
    
    # Connect WebSocket for real-time events
    ws = conn.connect_websocket()
    ws = await ws.connect()
    
    # Visual index — what is the developer doing on screen?
    if screen_stream and sandbox_id:
        screen_stream.index_visuals(
            prompt="""
            You are watching a software developer's screen. In one sentence, describe:
            - What application is active (VSCode, terminal, browser, Slack, etc.)
            - What the developer is doing (writing code, debugging, reading docs, etc.)
            - Any visible errors, stack traces, or test failures
            - Any terminal commands visible
            - Any URLs or documentation pages open
            Be specific: mention file names, function names, error messages if visible.
            """,
            batch_config={
                "type": "time",
                "value": 30,
                "frame_count": 5,
            },
            model_name="google/gemma-4-31B-it",
            sandbox_id=sandbox_id,
            ws_connection_id=ws.connection_id,
        )
        print(f"Visual indexing started on {screen_stream.id}")
    
    # Audio index — what is the developer saying?
    if audio_stream and sandbox_id:
        audio_stream.index_audio(
            prompt="""
            Extract key information from this developer's audio:
            - Decisions made ("I'll use Redis for this")
            - Problems encountered ("this keeps failing because...")
            - Questions asked
            - Action items or TODOs mentioned
            """,
            batch_config={"type": "time", "value": 30},
            model_name="Qwen/Qwen3.5-27B",
            sandbox_id=sandbox_id,
            ws_connection_id=ws.connection_id,
        )
        
        # Raw transcription
        audio_stream.start_transcript(
            model_name="openai/whisper-large-v3-turbo",
            sandbox_id=sandbox_id,
            ws_connection_id=ws.connection_id,
        )
        print(f"Audio indexing + transcription started on {audio_stream.id}")
    
    # Error detection event
    if screen_stream:
        try:
            error_event = conn.create_event(
                event_prompt="Detect when a developer encounters an error: stack trace, failed test, exception, build failure, or error message on screen",
                label="error_detected",
            )
            scene_index = screen_stream.get_scene_index()
            if scene_index:
                scene_index.create_alert(
                    event_id=error_event,
                    callback_url=f"{_get_backend_url()}/webhooks/error-detected",
                    ws_connection_id=ws.connection_id,
                )
                print("Error detection alert created.")
        except Exception as e:
            print(f"Error detection setup failed (non-critical): {e}")
    
    # Listen for WebSocket events
    await _listen_for_events(ws, session_id)


async def _listen_for_events(ws, session_id: str):
    """Process incoming WebSocket events from VideoDB."""
    try:
        async for message in ws:
            channel = message.get("channel", "")
            data = message.get("data", {})
            
            if channel == "transcript":
                save_transcript_chunk({
                    "id": str(uuid.uuid4()),
                    "session_id": session_id,
                    "text": data.get("text", ""),
                    "timestamp": data.get("timestamp", 0),
                    "is_final": data.get("is_final", False),
                })
            
            elif channel == "alert":
                save_error_event({
                    "id": str(uuid.uuid4()),
                    "episode_id": None,
                    "timestamp": data.get("timestamp", 0),
                    "description": data.get("description", "Error detected"),
                    "rtstream_id": data.get("rtstream_id"),
                })
            
            elif channel in ("scene_index", "audio_index"):
                print(f"[{channel}] {data.get('status', 'event received')}")
    
    except Exception as e:
        print(f"WebSocket listener error: {e}")


def _get_backend_url() -> str:
    import os
    return os.getenv("BACKEND_URL", "http://localhost:8000")
