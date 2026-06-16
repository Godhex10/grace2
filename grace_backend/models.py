import datetime
from sqlalchemy import Column, Integer, Text, DateTime, String, CheckConstraint
from database import Base

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(Text, nullable=False)
    status = Column(String, CheckConstraint("status IN ('todo', 'done')"), default="todo")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    due_date = Column(DateTime, nullable=True)

class InteractionLog(Base):
    __tablename__ = "interaction_log"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    user_input = Column(Text, nullable=False)
    input_type = Column(String, CheckConstraint("input_type IN ('text', 'voice')"), nullable=False)
    grace_response = Column(Text, nullable=True)
    response_modality = Column(String, CheckConstraint("response_modality IN ('voice_only', 'widget_only', 'hybrid')"), nullable=False)
    triggered_widgets = Column(Text, nullable=True)  # JSON-string representation: e.g., '["WIDGET_WEATHER"]'
    layout_context = Column(Text, nullable=False)    # Operational focus layout context state

class LongTermMemory(Base):
    __tablename__ = "long_term_memory"

    id = Column(Integer, primary_key=True, index=True)
    fact_context = Column(Text, nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)