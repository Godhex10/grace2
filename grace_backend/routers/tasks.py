# routers/tasks.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from datetime import datetime

from database import get_db
import models

router = APIRouter(prefix="/api/tasks", tags=["Kanban Operations"])

class TaskCreate(BaseModel):
    title: str

class TaskUpdate(BaseModel):
    status: str

class TaskResponse(BaseModel):
    id: int
    title: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

@router.get("/", response_model=List[TaskResponse])
def get_all_tasks(db: Session = Depends(get_db)):
    """
    Fetch all persistent cards out of the SQLite task table to hydrate the UI.
    """
    return db.query(models.Task).order_by(models.Task.created_at.desc()).all()

@router.post("/", response_model=TaskResponse)
def create_new_task(payload: TaskCreate, db: Session = Depends(get_db)):
    """
    Saves a new task item directly onto the database array.
    """
    if not payload.title.strip():
        raise HTTPException(status_code=400, detail="Task title content cannot be empty.")
        
    new_task = models.Task(title=payload.title.strip(), status="todo")
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

@router.put("/{task_id}")
def update_task_status(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db)):
    """
    Updates a task's status to a specific column (todo, inprog, or done).
    """
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Requested task target identifier not found.")
        
    task.status = payload.status
    db.commit()
    db.refresh(task)
    return {"status": "updated", "id": task.id, "new_state": task.status}

@router.delete("/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """
    Hard deletion cleanup sequence to remove an item completely.
    """
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Requested task target identifier not found.")
    
    db.delete(task)
    db.commit()
    return {"status": "deleted", "id": task_id}