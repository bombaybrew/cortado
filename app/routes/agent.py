from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List, Optional
from pydantic import BaseModel

from ..database import get_session
from ..models import AgentConfig, Task
from .. import agents

router = APIRouter(prefix="/agent", tags=["agent"])

class AgentRunRequest(BaseModel):
    task_id: int
    agent_name: str
    architect_output: Optional[str] = None # For Developer flow

@router.get("s", response_model=List[AgentConfig])
async def list_agents(session: Session = Depends(get_session)):
    """Fetch all configured agent roles."""
    return session.exec(select(AgentConfig)).all()

@router.post("", response_model=AgentConfig)
async def upsert_agent(config: AgentConfig, session: Session = Depends(get_session)):
    """Add or update an agent configuration by name."""
    statement = select(AgentConfig).where(AgentConfig.name == config.name)
    existing = session.exec(statement).first()

    if existing:
        # Update
        existing.model = config.model
        existing.temperature = config.temperature
        existing.system_prompt = config.system_prompt
        existing.max_tokens = config.max_tokens
        session.add(existing)
        session.commit()
        session.refresh(existing)
        return existing
    else:
        # Create
        session.add(config)
        session.commit()
        session.refresh(config)
        return config

@router.delete("/{name}")
async def delete_agent(name: str, session: Session = Depends(get_session)):
    """Remove an agent by its unique name."""
    statement = select(AgentConfig).where(AgentConfig.name == name)
    agent = session.exec(statement).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    session.delete(agent)
    session.commit()
    return {"status": "ok", "message": f"Agent {name} deleted"}

@router.post("/run")
def run_agent_api(req: AgentRunRequest, session: Session = Depends(get_session)):
    """Execute an agent for a specific task."""
    task = session.get(Task, req.task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    try:
        if req.agent_name == "architect":
            result = agents.run_architect(task, session)
        elif req.agent_name == "developer":
            result = agents.run_developer(task, req.architect_output, session)
        else:
            # Generic Runner (fetches by name)
            statement = select(AgentConfig).where(AgentConfig.name == req.agent_name)
            config = session.exec(statement).first()
            if not config:
                raise HTTPException(status_code=404, detail=f"Agent config '{req.agent_name}' not found.")

            # Input logic? Default to task description
            result = agents.run_agent(task, config, task.description, session)

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
