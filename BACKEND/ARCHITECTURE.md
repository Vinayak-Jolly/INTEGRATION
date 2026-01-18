# 🏗️ Architecture Overview

## System Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frai System                               │
│                                                                   │
│  ┌──────────────┐         ┌──────────────┐                      │
│  │   Frontend   │ ───────▶│    Backend   │                      │
│  │     UI       │         │    Inbox     │                      │
│  └──────────────┘         └──────┬───────┘                      │
│                                   │                               │
│                           HTTP Events                             │
└───────────────────────────────────┼───────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│              Outbound Machine Plugin (This Project)              │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                  FastAPI Server                           │   │
│  │                  (plugin_api/app.py)                      │   │
│  │                                                            │   │
│  │  Endpoints:                                                │   │
│  │    • POST /plugin/init                                     │   │
│  │    • GET  /plugin/health                                   │   │
│  │    • GET  /plugin/status                                   │   │
│  │    • POST /plugin/handle_event                             │   │
│  │                                                            │   │
│  └────────────────────┬───────────────────────────────────────┘   │
│                       │                                           │
│                       │ Events: goal_created, tick                │
│                       │                                           │
│                       ▼                                           │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              OutboundAgent                                │   │
│  │            (agent/orchestrator.py)                        │   │
│  │                                                            │   │
│  │  State Machine:                                            │   │
│  │                                                            │   │
│  │    ┌──────┐  set_goal   ┌──────────┐                     │   │
│  │    │ idle │ ──────────▶ │ planning │                     │   │
│  │    └──────┘              └────┬─────┘                     │   │
│  │                               │ tick                       │   │
│  │                               ▼                            │   │
│  │                        ┌──────────┐                        │   │
│  │                        │ outreach │                        │   │
│  │                        └────┬─────┘                        │   │
│  │                             │ max_messages reached         │   │
│  │                             ▼                              │   │
│  │                       ┌───────────┐                        │   │
│  │                       │ completed │                        │   │
│  │                       └───────────┘                        │   │
│  │                                                            │   │
│  │  Actions:                                                  │   │
│  │    • send_message: "Hello, about {goal}"                  │   │
│  │    • wait_response: awaiting reply                        │   │
│  │    • complete: goal accomplished                          │   │
│  │    • none: no action needed                               │   │
│  │                                                            │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
└───────────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. Goal Creation

```
User → Frai UI → Frai Backend → POST /plugin/handle_event
                                    {
                                      "type": "goal_created",
                                      "goal": "Hire backend intern"
                                    }
                                    ↓
                            agent.set_goal(goal)
                                    ↓
                            state = "planning"
                                    ↓
                            Response: {"status": "goal_received"}
```

### 2. Agent Tick (Decision Loop)

```
Frai System → POST /plugin/handle_event
                {
                  "type": "tick"
                }
                ↓
        agent.decide_next()
                ↓
        [State Machine Logic]
                ↓
        Return Action:
          {
            "action": "send_message",
            "content": "Hello, about Hire backend intern",
            "reason": "starting_outreach"
          }
```

### 3. Status Check

```
Admin/Debug → GET /plugin/status
                ↓
        Return:
          {
            "goal": "Hire backend intern",
            "state": "outreach",
            "messages_sent": 1,
            "max_messages": 3
          }
```

## Component Breakdown

### 1. Entry Point (`main.py`)
```python
from plugin_api.app import app
```
- Minimal entry point
- Imports the FastAPI app
- Used by uvicorn to start the server

### 2. API Layer (`plugin_api/app.py`)
- **Responsibilities:**
  - HTTP endpoint handling
  - Event routing
  - Response formatting
- **Dependencies:**
  - FastAPI
  - Pydantic models
  - OutboundAgent

### 3. Agent (`agent/orchestrator.py`)
- **Responsibilities:**
  - State management
  - Decision logic
  - Goal tracking
- **State Variables:**
  - `goal`: Current goal string
  - `state`: Current state (idle/planning/outreach/completed)
  - `messages_sent`: Counter
  - `max_messages`: Limit (default: 3)

### 4. Models (`models/events.py`)
- **Responsibilities:**
  - Type definitions
  - Validation
  - Documentation
- **Models:**
  - `GoalCreatedEvent`
  - `TickEvent`
  - `PluginEvent`
  - `AgentAction`
  - `PluginHealthResponse`
  - `PluginInitResponse`

## Design Principles

### 1. **Separation of Concerns**
- API layer handles HTTP
- Agent handles business logic
- Models handle data validation

### 2. **Stateful Agent**
- Agent maintains state between requests
- State machine pattern for clarity
- Deterministic state transitions

### 3. **Event-Driven**
- System reacts to events
- No blocking operations
- Tick-based progression

### 4. **Autonomous Decision-Making**
- Agent decides actions based on state
- No hardcoded message sequences
- Goal-oriented behavior

## Extension Points

### 1. **Storage Layer** (storage/)
```python
class StateStore:
    def save_state(agent_state) -> None
    def load_state() -> AgentState
    def save_history(action) -> None
```

### 2. **Enhanced Agent Logic**
```python
class OutboundAgent:
    def plan_strategy(goal) -> List[Action]
    def generate_message(context) -> str
    def evaluate_response(response) -> bool
```

### 3. **Event Emission**
```python
class EventEmitter:
    def emit_outcome(result) -> None
    def emit_metrics(stats) -> None
```

### 4. **Human-in-the-Loop**
```python
class HumanApproval:
    def request_approval(action) -> bool
    def await_confirmation() -> Response
```

## Technology Choices

| Layer | Technology | Why |
|-------|------------|-----|
| Web Framework | FastAPI | Fast, modern, auto-docs |
| Validation | Pydantic | Type safety, validation |
| Server | Uvicorn | ASGI, hot reload |
| Language | Python 3.11 | Easy to extend, good ecosystem |

## Scalability Considerations

### Current (Single Instance)
- In-memory state
- Good for demos and hackathons
- State lost on restart

### Future (Multi-Instance)
- Redis for shared state
- PostgreSQL for persistence
- Event queue for coordination
- Horizontal scaling with load balancer

## Security Notes

### Current
- No authentication (MVP)
- No rate limiting
- Trust all inputs

### Production Needs
- [ ] API key authentication
- [ ] Rate limiting
- [ ] Input sanitization
- [ ] HTTPS only
- [ ] CORS configuration
- [ ] Environment secrets
