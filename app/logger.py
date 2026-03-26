from sqlmodel import Session
from .models import Task, AgentConfig, Log

def log_interaction(task: Task, config: AgentConfig, input_text: str, llm_result: dict, session: Session):
    log = Log(
        task_id=task.id,
        agent_name=config.name,
        input=input_text,
        output=llm_result["text"],
        tokens_in=llm_result["tokens_in"],
        tokens_out=llm_result["tokens_out"],
        cost=llm_result["cost"],
    )
    session.add(log)
    session.commit()
    session.refresh(log)
    return log
