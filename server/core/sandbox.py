"""
Sandbox lifecycle management for VideoDB compute credits.
Creates a medium-tier sandbox at app startup and exposes SANDBOX_ID.
"""

import threading
from videodb import connect, SandboxTier

# Module-level singleton — set after sandbox is ready
SANDBOX_ID = None
_sandbox = None


# NOTE: This function calls the VideoDB SDK to create and manage a sandbox
def create_sandbox():
    """Create a medium-tier sandbox in a background thread (non-blocking)."""
    thread = threading.Thread(target=_create_sandbox_sync, daemon=True)
    thread.start()
    print("Sandbox creation started in background...")


def _create_sandbox_sync():
    """Blocking sandbox creation — runs in background thread."""
    global SANDBOX_ID, _sandbox

    try:
        conn = connect()

        # Check if there's already an active sandbox we can reuse
        for sb in conn.list_sandboxes():
            if sb.status == "active" and sb.tier == "medium":
                SANDBOX_ID = sb.id
                _sandbox = sb
                print(f"Reusing existing sandbox: {SANDBOX_ID}")
                return

        # Create a new one
        _sandbox = conn.create_sandbox(tier=SandboxTier.medium)
        _sandbox.wait_for_ready(timeout=300, interval=5)
        SANDBOX_ID = _sandbox.id
        print(f"Sandbox ready: {SANDBOX_ID}, Status: {_sandbox.status}")
    except Exception as e:
        print(f"Sandbox creation failed: {e}")


# NOTE: This function calls the VideoDB SDK to stop the sandbox
def stop_sandbox():
    """Stop the sandbox on app shutdown."""
    global _sandbox
    if _sandbox:
        try:
            _sandbox.stop()
            print("Sandbox stopped.")
        except Exception as e:
            print(f"Error stopping sandbox: {e}")


def get_sandbox_id() -> str | None:
    """Get the current sandbox ID. Returns None if not ready yet."""
    return SANDBOX_ID


def is_sandbox_ready() -> bool:
    """Check if the sandbox is ready."""
    return SANDBOX_ID is not None
