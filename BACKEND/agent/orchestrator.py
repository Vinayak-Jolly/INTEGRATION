"""Agent orchestrator with database persistence and outcome events."""
from typing import Optional
from sqlalchemy.orm import Session
from storage.db import DatabaseManager
from storage.redis_queue import redis_queue
from BACKEND.plugin_api.config import config


class OutboundAgent:
    """Goal-driven agent that autonomously decides next actions."""
    
    def __init__(self, agent_id: str = "default", db: Optional[Session] = None):
        self.agent_id = agent_id
        self.db = db
        self.db_manager = DatabaseManager(db) if db else None
        
        # In-memory state (synced with DB)
        self.goal = None
        self.goal_id = None
        self.state = "idle"  # idle → planning → outreach → completed
        self.messages_sent = 0
        self.max_messages = config.MAX_MESSAGES
        
        # Load state from DB if available
        if self.db_manager:
            self._load_state_from_db()
    
    def _load_state_from_db(self):
        """Load agent state from database."""
        agent_state = self.db_manager.get_or_create_agent_state(self.agent_id)
        self.goal = agent_state.goal
        self.state = agent_state.state
        self.messages_sent = agent_state.messages_sent
        self.max_messages = agent_state.max_messages
    
    def _persist_state(self):
        """Persist current state to database."""
        if not self.db_manager:
            return
        
        self.db_manager.update_agent_state(
            agent_id=self.agent_id,
            goal=self.goal,
            state=self.state,
            messages_sent=self.messages_sent
        )
        
        # Also cache in Redis for fast access
        redis_queue.set_agent_state(
            self.agent_id,
            {
                "goal": self.goal,
                "state": self.state,
                "messages_sent": self.messages_sent,
                "max_messages": self.max_messages
            }
        )
    
    def _emit_outcome_event(self, event_type: str, event_data: dict):
        """Emit outcome event to Frai system."""
        if not self.db_manager:
            return
        
        # Log to database
        self.db_manager.log_outcome_event(
            agent_id=self.agent_id,
            goal_id=self.goal_id,
            event_type=event_type,
            event_data=event_data
        )
        
        # Publish to Redis channel for real-time processing
        redis_queue.publish_event(
            "frai:outcomes",
            {
                "agent_id": self.agent_id,
                "goal_id": self.goal_id,
                "event_type": event_type,
                "data": event_data
            }
        )
    
    def set_goal(self, goal: str):
        """Set a new goal and transition to planning state."""
        self.goal = goal
        self.state = "planning"
        self.messages_sent = 0
        
        # Create goal in database
        if self.db_manager:
            goal_record = self.db_manager.create_goal(self.agent_id, goal)
            self.goal_id = goal_record.id
        
        self._persist_state()
        
        # Emit goal received event
        self._emit_outcome_event("goal_received", {
            "goal": goal,
            "timestamp": "now"
        })
    
    def decide_next(self) -> dict:
        """Autonomous decision-making logic."""
        
        if self.goal is None:
            return {"action": "none", "reason": "no_goal_set"}
        
        if self.state == "idle":
            return {"action": "none", "reason": "waiting_for_goal"}
        
        if self.state == "planning":
            # Transition from planning to outreach
            self.state = "outreach"
            self._persist_state()
            
            # Emit planning complete event
            self._emit_outcome_event("planning_complete", {
                "next_state": "outreach"
            })
            
            # Queue async task for message sending
            message_content = f"Hello, about {self.goal}"
            redis_queue.enqueue("send_message", {
                "agent_id": self.agent_id,
                "goal_id": self.goal_id,
                "content": message_content
            })
            
            # Log message
            if self.db_manager:
                self.db_manager.log_outreach_message(
                    agent_id=self.agent_id,
                    goal_id=self.goal_id,
                    message_content=message_content,
                    message_type="initial"
                )
            
            return {
                "action": "send_message",
                "content": message_content,
                "reason": "starting_outreach"
            }
        
        if self.state == "outreach":
            self.messages_sent += 1
            self._persist_state()
            
            if self.messages_sent >= self.max_messages:
                self.state = "completed"
                self._persist_state()
                
                outcome = {
                    "status": "success",
                    "reason": "max_messages_reached",
                    "messages_sent": self.messages_sent
                }
                
                # Complete goal in database
                if self.db_manager and self.goal_id:
                    self.db_manager.complete_goal(self.goal_id, outcome)
                
                # Emit completion event
                self._emit_outcome_event("goal_completed", outcome)
                
                return {
                    "action": "complete",
                    "reason": "max_messages_reached",
                    "outcome": "success"
                }
            
            # Emit progress event
            self._emit_outcome_event("outreach_progress", {
                "messages_sent": self.messages_sent,
                "max_messages": self.max_messages
            })
            
            return {
                "action": "wait_response",
                "reason": "awaiting_reply",
                "messages_sent": self.messages_sent
            }
        
        if self.state == "completed":
            return {
                "action": "none",
                "reason": "goal_completed"
            }
        
        return {"action": "none", "reason": "unknown_state"}
