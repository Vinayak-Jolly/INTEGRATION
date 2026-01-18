"""Database models and connection management."""
from datetime import datetime
from typing import Optional
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from BACKEND.plugin_api.config import config

Base = declarative_base()


class AgentState(Base):
    """Agent lifecycle state storage."""
    __tablename__ = "agent_states"
    
    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String(255), unique=True, nullable=False, index=True)
    goal = Column(Text, nullable=True)
    state = Column(String(50), nullable=False, default="idle")  # idle, planning, outreach, completed
    messages_sent = Column(Integer, default=0)
    max_messages = Column(Integer, default=10)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    metadata = Column(JSON, nullable=True)  # Store additional state info


class Goal(Base):
    """Goal tracking."""
    __tablename__ = "goals"
    
    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String(255), nullable=False, index=True)
    goal_text = Column(Text, nullable=False)
    status = Column(String(50), nullable=False, default="active")  # active, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    outcome = Column(JSON, nullable=True)


class OutreachMessage(Base):
    """Outreach message history."""
    __tablename__ = "outreach_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String(255), nullable=False, index=True)
    goal_id = Column(Integer, nullable=True)
    message_content = Column(Text, nullable=False)
    message_type = Column(String(50), nullable=False)  # initial, followup, response
    recipient = Column(String(255), nullable=True)
    sent_at = Column(DateTime, default=datetime.utcnow)
    response_received = Column(Text, nullable=True)
    response_at = Column(DateTime, nullable=True)
    metadata = Column(JSON, nullable=True)


class OutcomeEvent(Base):
    """Track outcome events emitted to Frai."""
    __tablename__ = "outcome_events"
    
    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String(255), nullable=False, index=True)
    goal_id = Column(Integer, nullable=True)
    event_type = Column(String(100), nullable=False)
    event_data = Column(JSON, nullable=False)
    emitted_at = Column(DateTime, default=datetime.utcnow)


# Database connection and session management
engine = create_engine(config.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)


def get_db() -> Session:
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class DatabaseManager:
    """Database operations manager."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_or_create_agent_state(self, agent_id: str) -> AgentState:
        """Get or create agent state."""
        state = self.db.query(AgentState).filter(AgentState.agent_id == agent_id).first()
        if not state:
            state = AgentState(agent_id=agent_id)
            self.db.add(state)
            self.db.commit()
            self.db.refresh(state)
        return state
    
    def update_agent_state(
        self,
        agent_id: str,
        goal: Optional[str] = None,
        state: Optional[str] = None,
        messages_sent: Optional[int] = None,
        metadata: Optional[dict] = None
    ) -> AgentState:
        """Update agent state."""
        agent_state = self.get_or_create_agent_state(agent_id)
        
        if goal is not None:
            agent_state.goal = goal
        if state is not None:
            agent_state.state = state
        if messages_sent is not None:
            agent_state.messages_sent = messages_sent
        if metadata is not None:
            agent_state.metadata = metadata
        
        agent_state.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(agent_state)
        return agent_state
    
    def create_goal(self, agent_id: str, goal_text: str) -> Goal:
        """Create a new goal."""
        goal = Goal(agent_id=agent_id, goal_text=goal_text)
        self.db.add(goal)
        self.db.commit()
        self.db.refresh(goal)
        return goal
    
    def complete_goal(self, goal_id: int, outcome: dict) -> Goal:
        """Mark goal as completed."""
        goal = self.db.query(Goal).filter(Goal.id == goal_id).first()
        if goal:
            goal.status = "completed"
            goal.completed_at = datetime.utcnow()
            goal.outcome = outcome
            self.db.commit()
            self.db.refresh(goal)
        return goal
    
    def log_outreach_message(
        self,
        agent_id: str,
        message_content: str,
        message_type: str,
        goal_id: Optional[int] = None,
        recipient: Optional[str] = None,
        metadata: Optional[dict] = None
    ) -> OutreachMessage:
        """Log an outreach message."""
        message = OutreachMessage(
            agent_id=agent_id,
            goal_id=goal_id,
            message_content=message_content,
            message_type=message_type,
            recipient=recipient,
            metadata=metadata
        )
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        return message
    
    def log_outcome_event(
        self,
        agent_id: str,
        event_type: str,
        event_data: dict,
        goal_id: Optional[int] = None
    ) -> OutcomeEvent:
        """Log an outcome event."""
        event = OutcomeEvent(
            agent_id=agent_id,
            goal_id=goal_id,
            event_type=event_type,
            event_data=event_data
        )
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event
