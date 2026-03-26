import os
from sqlmodel import SQLModel, create_engine, Session
from . import models

# Get absolute path for sqlite file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sqlite_file_path = os.path.join(os.path.dirname(BASE_DIR), "cortado.db")
sqlite_url = f"sqlite:///{sqlite_file_path}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
