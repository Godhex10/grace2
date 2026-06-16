# routers/router_pipeline.py
import os
import re
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
import models
from routers.workspace import push_workspace_update
from services.audio import miso_voice
from services.system_ops import system_bridge

router = APIRouter(prefix="/api/command", tags=["Intelligence Routing Engine"])

class CommandInput(BaseModel):
    text: str
    input_type: str = "text"              # "text" or "voice"
    layout_context: str = "OPEN_GRID"      # Captured from frontend UI context state

@router.post("/process")
async def process_user_intent(payload: CommandInput, db: Session = Depends(get_db)):
    user_raw_string = payload.text.strip()
    layout_state = payload.layout_context
    
    if not user_raw_string:
        raise HTTPException(status_code=400, detail="Command payload text string cannot be empty.")

    # Base parameters for tracking execution
    triggered_widget = "WIDGET_CHAT"
    modality = "widget_only"
    response_text = ""
    audio_path = ""

    # =========================================================================
    # TIER 1: THE FAST PATH (Regex Matcher & Native OS Control) - ~50ms Latency
    # =========================================================================
    text_lower = user_raw_string.lower()
    tier_1_matched = False

    if re.search(r"\b(lock system|lock workstation|screen lock)\b", text_lower):
        response_text = system_bridge.execute_system_command("lock_session")
        triggered_widget = "WIDGET_SYS"
        tier_1_matched = True

    elif re.search(r"\b(open vscode|launch code editor|open vs code)\b", text_lower):
        response_text = system_bridge.execute_system_command("open_vscode")
        triggered_widget = "WIDGET_SYS"
        tier_1_matched = True

    elif re.search(r"\b(diagnostics|system status|hardware performance)\b", text_lower):
        diag_data = system_bridge.get_system_diagnostics()
        response_text = f"Diagnostics pull complete. System platform: {diag_data['os_platform']}. Operational parameters are stable."
        triggered_widget = "WIDGET_SYS"
        # We pass specific diagnostic metrics down the UI socket pipeline
        await push_workspace_update("WIDGET_SYS", {"diagnostics": diag_data})
        tier_1_matched = True

    elif re.search(r"\b(show weather|check weather|temperature)\b", text_lower):
        response_text = "Fetching current localized weather metrics."
        triggered_widget = "WIDGET_WEATHER"
        # Push mock weather details directly to fire up the weather widget
        await push_workspace_update("WIDGET_WEATHER", {"temp": "74°F", "condition": "Clear Sky"})
        tier_1_matched = True

    # =========================================================================
    # TIER 2: DEEP BRAIN FALLBACK (Conversational Synthesis)
    # =========================================================================
    if not tier_1_matched:
        # Check for Gemini API key configuration
        api_key = os.environ.get("GEMINI_API_KEY")
        if api_key:
            try:
                from google import genai
                client = genai.Client(api_key=api_key)
                # Structured system prompt establishing G.R.A.C.E.'s engineering persona
                prompt = f"System Persona: You are G.R.A.C.E., a grounded, engineering AI partner. Witty but concise. Current workspace context layout: {layout_state}. Respond cleanly to: {user_raw_string}"
                response = client.models.generate_content(
                    model='gemini-1.5-flash',
                    contents=prompt
                )
                response_text = response.text
            except Exception as e:
                response_text = f"Deep reasoning loop encounter error: {str(e)}"
        else:
            # Complete offline placeholder to safeguard quick visual debugging
            response_text = f"I parsed your abstract command: '{user_raw_string}'. To unblock full deep reasoning capability, configure your local GEMINI_API_KEY."

    # =========================================================================
    # VOICE SYNTHESIS BRIDGE (Miso Labs Voice Engine)
    # =========================================================================
    # If the user spoke to G.R.A.C.E., or if the system triggers a vital update, talk back
    if payload.input_type == "voice" or not tier_1_matched:
        modality = "hybrid"
        audio_path = await miso_voice.generate_speech(response_text)

    # =========================================================================
    # SSE BROADCAST & SQL LOG RECORDING
    # =========================================================================
    # 1. Update the Chat terminal interface instantly
    await push_workspace_update(
        target_widget="WIDGET_CHAT",
        payload={"message": response_text},
        modality=modality,
        audio_url=audio_path
    )

    # 2. Immutable persistence storage logging
    log_entry = models.InteractionLog(
        user_input=user_raw_string,
        input_type=payload.input_type,
        grace_response=response_text,
        response_modality=modality,
        triggered_widgets=triggered_widget,
        layout_context=layout_state
    )
    db.add(log_entry)
    db.commit()

    return {
        "pipeline_execution": "success",
        "matched_tier": 1 if tier_1_matched else 2,
        "modality_delivered": modality,
        "response_summary": response_text
    }