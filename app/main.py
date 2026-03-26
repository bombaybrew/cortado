import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager

from .database import create_db_and_tables
from .routes import agent, tasks, logs, settings, workspaces, fs, llm

# Path to static files
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB (creates .db file in cwd or wherever uvicorn is run from)
    create_db_and_tables()
    yield

app = FastAPI(
    title="Cortado — Agent-Augmented Dev Environment",
    lifespan=lifespan
)

# Routes
app.include_router(tasks.router, prefix="/api")
app.include_router(agent.router, prefix="/api")
app.include_router(logs.router, prefix="/api")
app.include_router(settings.router, prefix="/api")
app.include_router(workspaces.router, prefix="/api")
app.include_router(fs.router, prefix="/api")
app.include_router(llm.router, prefix="/api")

# Mount static files (at the root)
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")

@app.get("/health")
async def health():
    return {"status": "ok", "project": "cortado"}
