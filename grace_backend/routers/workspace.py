# routers/workspace.py
import asyncio
import json
from fastapi import APIRouter
from fastapi.responses import StreamingResponse

router = APIRouter(prefix="/api/workspace", tags=["Workspace Stream"])

# A global memory queue to instantly catch broadcast events across routers
workspace_broadcast_queue = asyncio.Queue()

async def event_generator():
    """
    Continuous, non-blocking network event loop pushing multiplexed 
    JSON channels directly to the frontend SPA shell.
    """
    try:
        while True:
            # Wait for data to arrive in our system queue
            event_data = await workspace_broadcast_queue.get()
            
            # Format according to standard SSE specs
            yield f"data: {json.dumps(event_data)}\n\n"
            
            # Clear task from background memory
            workspace_broadcast_queue.task_done()
            
    except asyncio.CancelledError:
        print("[SSE Multiplexer] Client disconnected from live stream workspace channel.")

@router.get("/stream")
async def stream_workspace_events():
    """
    The main, persistent single-socket channel for real-time dashboard interaction.
    """
    return StreamingResponse(event_generator(), media_type="text/event-stream")

async def push_workspace_update(target_widget: str, payload: dict, modality: str = "widget_only", audio_url: str = ""):
    """
    Helper function used by backend routers to dispatch text updates, voice responses, 
    and UI canvas configurations down a single channel.
    """
    event_packet = {
        "target_widget": target_widget,      # e.g., "WIDGET_WEATHER", "WIDGET_CHAT", "WIDGET_SYS"
        "response_modality": modality,        # "voice_only", "widget_only", or "hybrid"
        "audio_url": audio_url,              # Populated with Miso Labs URL when talking back
        "data": payload                       # The functional structural state update payload
    }
    await workspace_broadcast_queue.put(event_packet)