# 🚀 Quick Start Guide

## Install & Run (3 commands)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the server
python -m uvicorn main:app --reload

# 3. Open Swagger UI in browser
# http://127.0.0.1:8000/docs
```

## Test the Agent (3 steps)

### Option A: PowerShell Script (Automated)
```powershell
.\test_api.ps1
```

### Option B: Manual Testing

**Step 1: Send a Goal**
```bash
curl -X POST http://127.0.0.1:8000/plugin/handle_event \
  -H "Content-Type: application/json" \
  -d '{"type": "goal_created", "goal": "Hire backend intern"}'
```

**Step 2: Tick the Agent**
```bash
curl -X POST http://127.0.0.1:8000/plugin/handle_event \
  -H "Content-Type: application/json" \
  -d '{"type": "tick"}'
```
Run this 4 times to see the full lifecycle: planning → outreach → completed

**Step 3: Check Agent Status**
```bash
curl http://127.0.0.1:8000/plugin/status
```

## Key Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Root info |
| `/plugin/health` | GET | Health check |
| `/plugin/init` | POST | Initialize plugin |
| `/plugin/status` | GET | View agent state |
| `/plugin/handle_event` | POST | Send events to agent |

## Agent Lifecycle

```
idle → planning → outreach → completed
```

**Actions:**
- `send_message`: Agent decides to send a message
- `wait_response`: Agent is waiting for reply
- `complete`: Goal accomplished
- `none`: No action needed

## Demo Flow

1. Start server
2. Send goal via `goal_created` event
3. Tick agent multiple times
4. Watch state transitions in responses
5. Check `/plugin/status` to see current state

## Architecture

```
FastAPI Server (app.py)
    ↓
OutboundAgent (orchestrator.py)
    ↓
State Machine (idle/planning/outreach/completed)
    ↓
Action Decision (send_message/wait_response/complete)
```

## Next Steps

- Add persistent storage (Redis/PostgreSQL)
- Implement outcome event emission
- Add human-in-the-loop controls
- Dockerize the application
