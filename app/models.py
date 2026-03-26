from datetime import datetime
from typing import Optional, List
from sqlmodel import Field, SQLModel, Relationship

class Workspace(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    path: str = Field(unique=True) # Absolute path to local folder
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    tasks: List["Task"] = Relationship(back_populates="workspace")

class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    workspace_id: int = Field(foreign_key="workspace.id")
    title: str
    description: str
    status: str = "pending"   # pending | in_review | done
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    workspace: Workspace = Relationship(back_populates="tasks")
    messages: List["TaskMessage"] = Relationship(back_populates="task")

class TaskMessage(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    task_id: int = Field(foreign_key="task.id")
    role: str   # user | agent | system
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    task: Task = Relationship(back_populates="messages")

class AgentConfig(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)   # "architect" | "developer"
    model: str
    temperature: float = 0.7
    system_prompt: str
    max_tokens: int = 2048

class Log(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    task_id: int = Field(foreign_key="task.id")
    agent_name: str
    input: str
    output: str
    tokens_in: int
    tokens_out: int
    cost: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class Setting(SQLModel, table=True):
    key: str = Field(primary_key=True)
    value: str
