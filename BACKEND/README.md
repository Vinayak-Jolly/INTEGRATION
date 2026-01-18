# Outbound Machine - Core Backend Plugin

Goal-driven outbound agent system for the Frai hackathon track.

## 🎯 Concept

This is a **goal-driven, not message-driven** system. The agent:
- Receives a goal
- Autonomously decides next actions
- Tracks state through the lifecycle
- Emits outcomes when complete

## 🏗️ Architecture

```
idle → planning → outreach → completed
```

## 🚀 Setup

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the server

```bash
python -m uvicorn main:app --reload
```

Server runs at: `http://127.0.0.1:8000`

Swagger UI: `http://127.0.0.1:8000/docs`

## 🧪 Testing

### Test agent logic directly

```bash
python test_agent.py
```

### Test via API

**PowerShell (Windows)**
```powershell
.\test_api.ps1
```

**Manual testing with curl**

1. Check health
```bash
curl http://127.0.0.1:8000/plugin/health
```

2. Initialize plugin
```bash
curl -X POST http://127.0.0.1:8000/plugin/init
```

3. Check agent status
```bash
curl http://127.0.0.1:8000/plugin/status
```

4. Send a goal
```bash
curl -X POST http://127.0.0.1:8000/plugin/handle_event -H "Content-Type: application/json" -d "{\"type\": \"goal_created\", \"goal\": \"Hire backend intern\"}"
```

5. Tick the agent (repeat multiple times to see state transitions)
```bash
curl -X POST http://127.0.0.1:8000/plugin/handle_event -H "Content-Type: application/json" -d "{\"type\": \"tick\"}"
```

Expected flow:
- Tick 1: `send_message` (planning → outreach)
- Tick 2: `wait_response` 
- Tick 3: `wait_response`
- Tick 4: `complete` (outreach → completed)

**Check status between ticks:**
```bash
curl http://127.0.0.1:8000/plugin/status
```

## 📁 Project Structure

```
outbound-machine/
├── main.py                    # Entry point
├── plugin_api/
│   └── app.py                 # FastAPI endpoints (Frai-compatible)
├── agent/
│   └── orchestrator.py        # Agent decision logic
├── storage/                   # (planned) Persistence layer
├── test_agent.py              # Unit tests for agent
└── requirements.txt           # Python dependencies
```

## ✅ Current Status

- [x] Agent state machine (idle → planning → outreach → completed)
- [x] Frai plugin endpoints (/plugin/init, /health, /handle_event)
- [x] Goal ingestion and autonomous decision loop
- [x] Basic testing

## 🚧 Next Steps

- [ ] Add Pydantic schemas for events
- [ ] Implement persistent storage (Redis/PostgreSQL)
- [ ] Add outcome event emission
- [ ] Human-in-the-loop controls
- [ ] Dockerization
- [ ] Full Frai SDK integration
