import uuid
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from .config import WORKSPACE_ROOT
from .agent import run_agent
from .database import init_db, save_task, get_tasks

app = FastAPI(title="Autonomous Coding Agent API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TaskRequest(BaseModel):
    prompt: str = Field(min_length=5, max_length=4000)

@app.on_event("startup")
def startup():
    WORKSPACE_ROOT.mkdir(parents=True, exist_ok=True)
    init_db()

@app.get("/")
def home():
    return {"message": "Autonomous Coding Agent API is running"}

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/api/tasks")
def tasks():
    return get_tasks()

@app.post("/api/run")
def run_task(request: TaskRequest):
    task_id = str(uuid.uuid4())
    workspace = (WORKSPACE_ROOT / task_id).resolve()
    workspace.mkdir(parents=True, exist_ok=False)
    save_task(task_id, request.prompt, "running")
    try:
        result = run_agent(request.prompt, workspace)
        save_task(task_id, request.prompt, "completed", result["answer"])
        return {"task_id": task_id, **result}
    except Exception as exc:
        save_task(task_id, request.prompt, "failed", str(exc))
        raise HTTPException(status_code=500, detail=str(exc))
