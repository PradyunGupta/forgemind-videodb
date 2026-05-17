"""
ForgeMind Desktop Capture Client.
Runs on the developer's machine. Captures screen + mic via VideoDB CaptureClient.

Usage:
    python capture.py --user-id your-name --backend http://localhost:8000
"""

import argparse
import asyncio
import requests
from videodb import CaptureClient


async def run_capture(session_id: str, client_token: str, backend: str, user_id: str):
    """Start capture using the VideoDB CaptureClient binary."""
    
    # NOTE: This uses the VideoDB CaptureClient which communicates with a native binary
    client = CaptureClient(client_token=client_token)
    
    # Request permissions
    print("Requesting screen capture permission...")
    await client.request_permission("screen_capture")
    print("Requesting microphone permission...")
    await client.request_permission("microphone")
    
    # Discover available sources
    channels = await client.list_channels()
    print(f"Found {len(channels.displays)} display(s), {len(channels.mics)} mic(s)")
    
    # Select channels — use .default/.primary as per docs
    selected = []
    
    # Get primary display
    display = getattr(channels.displays, 'primary', None) or (channels.displays[0] if channels.displays else None)
    if display:
        display.is_primary = True
        display.store = True  # IMPORTANT: persist the recording
        selected.append(display)
        print(f"  Display: {display.name} (store=True)")
    
    # Get default mic
    mic = getattr(channels.mics, 'default', None) or (channels.mics[0] if channels.mics else None)
    if mic:
        mic.store = True  # IMPORTANT: persist the recording
        selected.append(mic)
        print(f"  Mic: {mic.name} (store=True)")
    
    # Get system audio if available
    sys_audio = getattr(channels, 'system_audio', None)
    if sys_audio:
        sa = getattr(sys_audio, 'default', None) or (sys_audio[0] if sys_audio else None)
        if sa:
            sa.store = True
            selected.append(sa)
            print(f"  System Audio: {sa.name} (store=True)")
    
    if not selected:
        print("No channels available for capture. Exiting.")
        return
    
    # Start recording
    print()
    await client.start_session(
        capture_session_id=session_id,
        channels=selected,
    )
    
    print("ForgeMind is now capturing your workflow.")
    print("Press Ctrl+C to stop.")
    print()
    
    try:
        # Listen for events while recording
        async for event in client.events():
            event_type = event.get("event", "")
            if event_type:
                print(f"  [{event_type}] {event.get('data', {})}")
            # Break on recording-complete or error
            if event_type in ("recording-complete", "error"):
                break
    except (KeyboardInterrupt, asyncio.CancelledError):
        pass
    
    # Stop recording — give the binary time to flush upload buffers
    print()
    print("Stopping capture and uploading...")
    await client.stop_session()
    
    # Wait for upload buffers to flush
    print("Waiting for upload to complete (45s)...")
    await asyncio.sleep(45)
    
    await client.shutdown()
    print("Upload complete.")
    
    # Notify backend to finalize the episode
    print("Notifying backend to process episode...")
    try:
        resp = requests.post(
            f"{backend}/capture/stop",
            params={"session_id": session_id, "user_id": user_id},
        )
        if resp.ok:
            result = resp.json()
            print(f"Result: {result.get('message', result)}")
        else:
            print(f"Backend returned: {resp.status_code} - {resp.text}")
    except Exception as e:
        print(f"Backend notification failed: {e}")
    
    print()
    print("ForgeMind is processing your session.")
    print("Wait 1-2 minutes, then refresh the app to see your episode.")


def main():
    parser = argparse.ArgumentParser(description="ForgeMind Capture Client")
    parser.add_argument("--user-id", required=True, help="Your user identifier")
    parser.add_argument("--backend", default="http://localhost:8000", help="ForgeMind backend URL")
    args = parser.parse_args()
    
    print(f"ForgeMind Capture Client")
    print(f"User: {args.user_id}")
    print(f"Backend: {args.backend}")
    print()
    
    # Request a capture session from the backend
    print("Starting capture session...")
    resp = requests.post(
        f"{args.backend}/capture/start",
        params={"user_id": args.user_id},
    )
    resp.raise_for_status()
    data = resp.json()
    
    session_id = data["session_id"]
    client_token = data["client_token"]
    
    print(f"Session ID: {session_id}")
    print()
    
    # Run the async capture loop
    try:
        asyncio.run(run_capture(session_id, client_token, args.backend, args.user_id))
    except KeyboardInterrupt:
        print("\nCapture interrupted.")


if __name__ == "__main__":
    main()
