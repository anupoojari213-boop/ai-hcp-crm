from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Optional, Dict, Any

from agent.graph import run_agent
from db.models import init_db, get_db, Interaction

app = FastAPI(title="AI-First HCP CRM Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


class ChatRequest(BaseModel):
    message: str
    current_state: Dict[str, Any] = {}


class ChatResponse(BaseModel):
    agent_reply: str
    state_patch: Dict[str, Any]
    tool_used: str


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    result = run_agent(req.message, req.current_state)
    return result


class SaveRequest(BaseModel):
    state: Dict[str, Any]


@app.post("/interactions")
def save_interaction(req: SaveRequest, db: Session = Depends(get_db)):
    record = Interaction(hcp_name=req.state.get("hcp_name"), data=req.state)
    db.add(record)
    db.commit()
    return {"id": record.id, "status": "saved"}


@app.get("/interactions")
def list_interactions(db: Session = Depends(get_db)):
    rows = db.query(Interaction).order_by(Interaction.created_at.desc()).all()
    return [{"id": r.id, "hcp_name": r.hcp_name, "data": r.data} for r in rows]


@app.get("/health")
def health():
    return {"status": "ok"}
