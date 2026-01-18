"""Pydantic models for plugin events and responses."""
from pydantic import BaseModel, Field
from typing import Literal, Optional


# --- INCOMING EVENTS ---

class GoalCreatedEvent(BaseModel):
    """Event when a new goal is created."""
    type: Literal["goal_created"] = "goal_created"
    goal: str = Field(..., description="The goal to accomplish")


class TickEvent(BaseModel):
    """Event to tick the agent forward."""
    type: Literal["tick"] = "tick"


class PluginEvent(BaseModel):
    """Base event model for plugin handle_event endpoint."""
    type: str


# --- AGENT ACTIONS ---

class AgentAction(BaseModel):
    """Response from agent decision logic."""
    action: str = Field(..., description="The action to take")
    reason: str = Field(..., description="Why this action was chosen")
    content: Optional[str] = Field(None, description="Message content if action is send_message")
    messages_sent: Optional[int] = Field(None, description="Number of messages sent so far")
    outcome: Optional[str] = Field(None, description="Final outcome if action is complete")


# --- PLUGIN RESPONSES ---

class PluginHealthResponse(BaseModel):
    """Health check response."""
    status: Literal["healthy", "unhealthy"] = "healthy"


class PluginInitResponse(BaseModel):
    """Initialization response."""
    status: Literal["initialized"] = "initialized"
    version: str = "0.1.0"


class EventHandledResponse(BaseModel):
    """Response after handling an event."""
    status: str
    data: Optional[dict] = None
