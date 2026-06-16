# routers/logs.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from datetime import datetime

from database import get_db
import models

router = APIRouter(prefix="/api/logs", tags=["System Audit Logs"])

class LogResponse(BaseModel):
    id: int
    timestamp: datetime
    user_input: str
    input_type: str
    grace_response: str
    response_modality: str
    triggered_widgets: str
    layout_context: str

    class Config:
        from_attributes = True

@router.get("/", response_model=List[LogResponse])
def get_interaction_audit_trail(limit: int = 20, db: Session = Depends(get_db)):
    """
    Pulls a chronological history of system executions and vocal modal exchanges.
    """
    return db.query(models.InteractionLog).order_by(models.InteractionLog.timestamp.desc()).limit(limit).all()