import os
from sqlmodel import Session, select
from .database import engine, create_db_and_tables
from .models import AgentConfig

def seed():
    # 1. Ensure tables exist
    create_db_and_tables()

    # 2. Get defaults from prompts (if you want to be dynamic)
    # But for now, we'll just hardcode the base values for seeding
    with Session(engine) as session:
        # Architect
        architect = session.exec(select(AgentConfig).where(AgentConfig.name == "architect")).first()
        if not architect:
            print("Seeding Architect...")
            with open(os.path.join(os.path.dirname(__file__), "prompts/architect.txt"), "r") as f:
                prompt = f.read()

            architect = AgentConfig(
                name="architect",
                model="mistralai/Mixtral-8x7B-Instruct-v0.1",
                temperature=0.4,
                system_prompt=prompt,
                max_tokens=2048
            )
            session.add(architect)

        # Developer
        developer = session.exec(select(AgentConfig).where(AgentConfig.name == "developer")).first()
        if not developer:
            print("Seeding Developer...")
            with open(os.path.join(os.path.dirname(__file__), "prompts/developer.txt"), "r") as f:
                prompt = f.read()

            developer = AgentConfig(
                name="developer",
                model="meta-llama/Llama-3.1-70B-Instruct-Turbo", # Fixed naming
                temperature=0.2,
                system_prompt=prompt,
                max_tokens=4096
            )
            session.add(developer)

        session.commit()

if __name__ == "__main__":
    seed()
