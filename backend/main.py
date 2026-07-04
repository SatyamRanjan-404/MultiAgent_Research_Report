from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import time

app = FastAPI(title="Nexus Research Platform API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"status": "online", "service": "Nexus Routing API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": time.time()}

from typing import Dict
from pydantic import BaseModel
import asyncio
from agents.graph import build_graph

class QueryRequest(BaseModel):
    query: str

from db import engine, Base
from sqlalchemy import text

@app.on_event("startup")
async def startup_event():
    try:
        with engine.connect() as conn:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
            conn.commit()
        Base.metadata.create_all(bind=engine)
        print("Database initialized.")
    except Exception as e:
        print(f"Failed to initialize database: {e}")

graph = build_graph()

@app.post("/api/research")
async def start_research(req: QueryRequest):
    return {"status": "started", "query": req.query, "job_id": "job_123"}

@app.websocket("/ws/agent-stream/{job_id}")
async def websocket_endpoint(websocket: WebSocket, job_id: str):
    await websocket.accept()
    try:
        # We simulate running the graph here for the job
        # In a real setup, we would listen to a Redis PubSub channel that the Celery workers emit to
        # For now, we'll iterate through the graph locally and send each state change over the websocket
        initial_state = {"job_id": job_id, "query": "test query", "domain": "general"}
        for output in graph.stream(initial_state):
             for key, value in output.items():
                 await websocket.send_json({"agent": key, "state": value})
                 await asyncio.sleep(1) # simulate think time
        await websocket.send_json({"status": "done"})
    except WebSocketDisconnect:
        print("Client disconnected")

from agents.memory import retrieve_context
from agents.llm import call_llm

class FollowupRequest(BaseModel):
    job_id: str
    question: str

@app.post("/api/followup")
async def ask_followup(req: FollowupRequest):
    context = retrieve_context(req.job_id, req.question, top_k=3)
    if not context:
        return {"answer": "I don't have enough context from the original research to answer this. It may require a new full research job."}
    
    ctx_str = "\n".join([f"Source: {c['source']}\n{c['content']}" for c in context])
    messages = [
        {"role": "system", "content": "You are a research Q&A memory agent. Answer the user's question explicitly and ONLY using the provided Context. If the context does not contain the answer, do not guess, just say you don't know based on the report."},
        {"role": "user", "content": f"Context:\n{ctx_str}\n\nQuestion: {req.question}"}
    ]
    resp = call_llm(messages)
    return {"answer": resp, "sources_used": [c["source"] for c in context]}

