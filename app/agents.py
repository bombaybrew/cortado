from sqlmodel import select, Session
from .models import Task, AgentConfig, Setting
from . import llm
from . import logger

def run_agent(task: Task, config: AgentConfig, input_text: str, session: Session) -> dict:
    """Run an arbitrary agent and log the interaction."""
    # 0. Get API Key from DB or Env
    statement = select(Setting).where(Setting.key == "together_api_key")
    setting = session.exec(statement).first()
    api_key = setting.value if setting else None

    # 1. Call LLM
    result = llm.generate(input_text, config, api_key=api_key)

    # 2. Log result
    logger.log_interaction(task, config, input_text, result, session)

    return result

def run_architect(task: Task, session: Session) -> dict:
    """Fetch Architect config and execute."""
    statement = select(AgentConfig).where(AgentConfig.name == "architect")
    config = session.exec(statement).first()

    if not config:
        raise ValueError("Architect config not found in database.")

    prompt = f"Title: {task.title}\nDescription: {task.description}"
    return run_agent(task, config, prompt, session)

def run_developer(task: Task, architect_output: str, session: Session) -> dict:
    """Fetch Developer config and execute."""
    statement = select(AgentConfig).where(AgentConfig.name == "developer")
    config = session.exec(statement).first()

    if not config:
        raise ValueError("Developer config not found in database.")

    plan_context = f"Architect Plan:\n{architect_output}\n\n" if architect_output else ""
    prompt = (
        f"Task Description: {task.description}\n\n"
        f"{plan_context}"
        "Implement ONLY the code specified."
    )
    return run_agent(task, config, prompt, session)
