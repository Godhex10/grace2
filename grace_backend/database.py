import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./grace_core.db"

# Multi-threaded connection architecture optimized for background streaming logs
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Context-managed database session iterator
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()