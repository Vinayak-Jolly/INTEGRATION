from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager
from agent.orchestrator import OutboundAgent
from models.events import (
    PluginEvent,
    PluginHealthResponse,
    PluginInitResponse,
    AgentAction,
)
from storage.db import init_db, get_db, SessionLocal
from storage.redis_queue import redis_queue
from BACKEND.plugin_api.config import config


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup: Initialize database
    init_db()
    print("Database initialized")
    yield
    # Shutdown: cleanup if needed
    print("Shutting down")


app = FastAPI(
    title="Outbound Machine Plugin",
    description="Goal-driven outbound agent system",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "name": "Outbound Machine Plugin",
        "status": "running",
        "version": "0.1.0"
    }


# --- FRAI PLUGIN ENDPOINTS ---

@app.post("/plugin/init", response_model=PluginInitResponse)
def plugin_init() -> PluginInitResponse:
    """Initialize the plugin."""
    return PluginInitResponse(
        status="initialized",
        version="0.1.0"
    )


@app.get("/plugin/health", response_model=PluginHealthResponse)
def plugin_health() -> PluginHealthResponse:
    """Health check endpoint."""
    # Check Redis connection
    redis_healthy = redis_queue.ping()
    
    # Check database connection
    db_healthy = True
    try:
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
    except Exception:
        db_healthy = False
    
    status = "healthy" if (redis_healthy and db_healthy) else "unhealthy"
    return PluginHealthResponse(status=status)


@app.get("/plugin/status")
def plugin_status(agent_id: str = "default", db: Session = Depends(get_db)):
    """Get current agent status and state."""
    agent = OutboundAgent(agent_id=agent_id, db=db)
    return {
        "agent_id": agent.agent_id,
        "goal": agent.goal,
        "state": agent.state,
        "messages_sent": agent.messages_sent,
        "max_messages": agent.max_messages,
        "queue_length": redis_queue.queue_length(),
    }


@app.post("/plugin/handle_event")
def handle_event(event: PluginEvent, agent_id: str = "default", db: Session = Depends(get_db)):
    """Handle incoming events from Frai system."""
    event_type = event.type
    agent = OutboundAgent(agent_id=agent_id, db=db)

    if event_type == "goal_created":
        # Extract goal from event dict
        goal = event.model_dump().get("goal")
        if goal:
            agent.set_goal(goal)
            return {"status": "goal_received", "goal": goal, "agent_id": agent_id}
        return {"status": "error", "message": "No goal provided"}

    if event_type == "tick":
        action = agent.decide_next()
        return {"status": "action_decided", "action": action, "agent_id": agent_id}

    return {"status": "ignored", "event_type": event_type}

