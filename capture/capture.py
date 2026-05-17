"""
ForgeMind Desktop Capture Client.
Runs on the developer's machine. Captures screen + mic via VideoDB SDK.
Uses a client token (never the API key directly).

Usage:
    python capture.py --user-id your-name --backend http://localhost:8000
"""

import argparse
import time
import requests
import videodb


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
    
    # NOTE: This calls the VideoDB SDK to connect with the client token and start capture
    conn = videodb.connect(client_token=client_token)
    cap = conn.get_capture_session(session_id)
    cap.start()
    
    print("ForgeMind is now capturing your workflow.")
    print("Press Ctrl+C to stop.")
    print()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print()
        print("Stopping capture...")
        cap.stop()
        
        # Notify backend to finalize the episode
        resp = requests.post(
            f"{args.backend}/capture/stop",
            params={"session_id": session_id, "user_id": args.user_id},
        )
        if resp.ok:
            result = resp.json()
            print(f"Capture stopped. Episode ID: {result.get('episode_id')}")
        else:
            print(f"Capture stopped. Backend finalization returned: {resp.status_code}")
        
        print("ForgeMind is processing your session. Check the app for your episode.")


if __name__ == "__main__":
    main()
