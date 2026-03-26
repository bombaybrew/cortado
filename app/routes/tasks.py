from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List, Optional
from pydantic import BaseModel
from ..database import get_session
from ..models import Task, TaskMessage

router = APIRouter(prefix="/task", tags=["tasks"])

class TaskCreate(BaseModel):
    workspace_id: int
    title: str
    description: str

class MessageCreate(BaseModel):
    role: str
    content: str

@router.post("", response_model=Task)
async def create_task(task: TaskCreate, session: Session = Depends(get_session)):
    """Create a new development task linked to a workspace."""
    # Ensure workspace exists
    db_task = Task(workspace_id=task.workspace_id, title=task.title, description=task.description)
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    
    # Save the initial description as the first message
    msg = TaskMessage(task_id=db_task.id, role="user", content=task.description)
    session.add(msg)
    session.commit()
    
    return db_task

@router.get("s", response_model=List[Task])
async def list_tasks(workspace_id: Optional[int] = None, session: Session = Depends(get_session)):
    """Fetch tasks for a specific workspace, or all if none provided."""
    statement = select(Task).order_by(Task.created_at.desc())
    if workspace_id:
        statement = statement.where(Task.workspace_id == workspace_id)
    return session.exec(statement).all()

@router.get("/{task_id}", response_model=Task)
async def get_task(task_id: int, session: Session = Depends(get_session)):
    """Fetch a single task by ID."""
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.get("/{task_id}/messages", response_model=List[TaskMessage])
async def get_task_messages(task_id: int, session: Session = Depends(get_session)):
    """Fetch the conversation history for a task."""
    statement = select(TaskMessage).where(TaskMessage.task_id == task_id).order_by(TaskMessage.created_at.asc())
    return session.exec(statement).all()

@router.post("/{task_id}/message", response_model=TaskMessage)
async def add_task_message(task_id: int, msg: MessageCreate, session: Session = Depends(get_session)):
    """Add a new message (user/agent/system) to the task history."""
    db_msg = TaskMessage(task_id=task_id, role=msg.role, content=msg.content)
    session.add(db_msg)
    session.commit()
    session.refresh(db_msg)
    return db_msg
