import os
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from pydantic import BaseModel
from ..database import get_session
from ..models import Workspace, Task

router = APIRouter(prefix="/workspace", tags=["workspaces"])

class WorkspaceCreate(BaseModel):
    name: str
    path: str

@router.post("", response_model=Workspace)
async def create_workspace(req: WorkspaceCreate, session: Session = Depends(get_session)):
    """Register a new workspace on the local disk."""
    # Ensure path is absolute
    req.path = os.path.abspath(req.path)

    if not os.path.exists(req.path):
        raise HTTPException(status_code=400, detail="The specified path does not exist on your computer.")

    statement = select(Workspace).where(Workspace.path == req.path)
    existing = session.exec(statement).first()
    if existing:
        return existing

    db_workspace = Workspace(name=req.name, path=req.path)
    session.add(db_workspace)
    session.commit()
    session.refresh(db_workspace)
    return db_workspace

@router.get("s", response_model=List[Workspace])
async def list_workspaces(session: Session = Depends(get_session)):
    """Fetch all registered projects."""
    return session.exec(select(Workspace)).all()

@router.get("/{workspace_id}/stats")
async def get_workspace_stats(workspace_id: int, session: Session = Depends(get_session)):
    """Rapidly scan the workspace for file counts."""
    ws = session.get(Workspace, workspace_id)
    if not ws:
        raise HTTPException(status_code=404, detail="Workspace not found")

    file_count = 0
    dir_count = 0
    ignored_patterns = {".venv", "node_modules", ".git", "__pycache__"}

    try:
        for root, dirs, files in os.walk(ws.path):
            # Skip ignored directories to optimize
            dirs[:] = [d for d in dirs if d not in ignored_patterns]
            file_count += len(files)
            dir_count += len(dirs)

        return {
            "name": ws.name,
            "path": ws.path,
            "file_count": file_count,
            "dir_count": dir_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
