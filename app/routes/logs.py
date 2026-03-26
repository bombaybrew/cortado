from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select, func
from typing import List, Optional
from ..database import get_session
from ..models import Log

router = APIRouter(prefix="/log", tags=["logs"])

@router.get("s")
async def list_logs(
    task_id: Optional[int] = None,
    agent: Optional[str] = None,
    limit: int = Query(default=50, le=100),
    session: Session = Depends(get_session)
):
    """Fetch all history of agent interactions + aggregate cost metadata."""
    statement = select(Log).order_by(Log.timestamp.desc()).limit(limit)

    if task_id:
        statement = statement.where(Log.task_id == task_id)
    if agent:
        statement = statement.where(Log.agent_name == agent)

    logs = session.exec(statement).all()

    # Aggregate costs
    total_cost_stmt = select(func.sum(Log.cost))
    if task_id:
        total_cost_stmt = total_cost_stmt.where(Log.task_id == task_id)

    total_cost = session.exec(total_cost_stmt).one() or 0.0

    return {
        "logs": logs,
        "total_cost": round(float(total_cost), 6)
    }
