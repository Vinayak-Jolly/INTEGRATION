# 🗺️ Development Roadmap

## Current State: MVP Complete ✅

The core goal-driven agent system is functional and demo-ready.

---

## Phase 1: Basic Persistence (Next Priority)

### 1.1 Add Redis for State Management
**Priority:** High  
**Effort:** 1-2 hours

- [ ] Add `redis` to requirements.txt
- [ ] Create `storage/redis_store.py`
- [ ] Implement `save_agent_state(agent)`
- [ ] Implement `load_agent_state() -> AgentState`
- [ ] Update `app.py` to persist on each state change
- [ ] Test state recovery after server restart

**Files to create:**
```python
# storage/redis_store.py
import redis
import json

class RedisStore:
    def __init__(self, host='localhost', port=6379):
        self.client = redis.Redis(host=host, port=port)
    
    def save_agent_state(self, agent):
        state = {
            'goal': agent.goal,
            'state': agent.state,
            'messages_sent': agent.messages_sent
        }
        self.client.set('agent:state', json.dumps(state))
    
    def load_agent_state(self):
        data = self.client.get('agent:state')
        return json.loads(data) if data else None
```

### 1.2 Add PostgreSQL for History
**Priority:** Medium  
**Effort:** 2-3 hours

- [ ] Add `psycopg2` and `sqlalchemy` to requirements.txt
- [ ] Create `storage/database.py` with SQLAlchemy models
- [ ] Create tables: `goals`, `actions`, `outcomes`
- [ ] Log every action to database
- [ ] Create `/plugin/history` endpoint to view past actions

---

## Phase 2: Enhanced Agent Intelligence

### 2.1 Dynamic Message Generation
**Priority:** High  
**Effort:** 2-3 hours

- [ ] Integrate OpenAI or local LLM
- [ ] Create `agent/message_generator.py`
- [ ] Generate personalized messages based on goal
- [ ] Add context awareness (previous messages, responses)

**Implementation idea:**
```python
# agent/message_generator.py
class MessageGenerator:
    def generate(self, goal, context, attempt_number):
        # Use LLM to generate contextual message
        prompt = f"Generate outreach message for: {goal}"
        return llm.complete(prompt)
```

### 2.2 Multi-Step Planning
**Priority:** Medium  
**Effort:** 3-4 hours

- [ ] Break goals into sub-goals
- [ ] Create `agent/planner.py`
- [ ] Generate action sequence upfront
- [ ] Track progress through plan

### 2.3 Response Evaluation
**Priority:** Medium  
**Effort:** 2-3 hours

- [ ] Add `response_received` event type
- [ ] Implement sentiment analysis
- [ ] Decide next action based on response
- [ ] Adjust strategy dynamically

---

## Phase 3: Human-in-the-Loop

### 3.1 Approval Gates
**Priority:** High (for safety)  
**Effort:** 2-3 hours

- [ ] Add `approval_pending` state
- [ ] Create `/plugin/approve` endpoint
- [ ] Queue actions for human review
- [ ] Resume after approval

**Flow:**
```
planning → approval_pending → (human approves) → outreach
```

### 3.2 Manual Override
**Priority:** Medium  
**Effort:** 1-2 hours

- [ ] Add `/plugin/override` endpoint
- [ ] Allow manual message editing
- [ ] Allow manual state transitions

---

## Phase 4: Production Readiness

### 4.1 Docker Containerization
**Priority:** High  
**Effort:** 1-2 hours

- [ ] Create `Dockerfile`
- [ ] Create `docker-compose.yml` (with Redis, PostgreSQL)
- [ ] Test full stack in containers
- [ ] Document container usage

**Dockerfile template:**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 4.2 Environment Configuration
**Priority:** High  
**Effort:** 1 hour

- [ ] Create `.env.example`
- [ ] Use `python-dotenv`
- [ ] Configure Redis/PostgreSQL URLs from env
- [ ] Configure API keys from env

### 4.3 Logging & Monitoring
**Priority:** Medium  
**Effort:** 2-3 hours

- [ ] Add structured logging (loguru or structlog)
- [ ] Log all events and state changes
- [ ] Add metrics endpoint (Prometheus format)
- [ ] Create health check with dependencies

### 4.4 Error Handling
**Priority:** High  
**Effort:** 2-3 hours

- [ ] Add try/catch around agent logic
- [ ] Return proper HTTP error codes
- [ ] Add retry logic for failed actions
- [ ] Implement circuit breaker pattern

---

## Phase 5: Frai SDK Integration

### 5.1 Event Emission
**Priority:** High  
**Effort:** 2-3 hours

- [ ] Install Frai SDK
- [ ] Emit `outcome_completed` events
- [ ] Emit `message_sent` events
- [ ] Emit `approval_requested` events

### 5.2 Bidirectional Communication
**Priority:** Medium  
**Effort:** 3-4 hours

- [ ] Listen to Frai event stream
- [ ] Handle `response_received` from Frai
- [ ] Handle `user_feedback` from Frai
- [ ] Update agent state reactively

### 5.3 Plugin Marketplace
**Priority:** Low  
**Effort:** 1-2 hours

- [ ] Create `plugin.yaml` manifest
- [ ] Add screenshots and docs
- [ ] Publish to Frai marketplace

---

## Phase 6: Advanced Features

### 6.1 A/B Testing
- [ ] Support multiple message strategies
- [ ] Track success rates
- [ ] Auto-optimize strategy selection

### 6.2 Templates & Personas
- [ ] Define message templates
- [ ] Support different outreach personas
- [ ] Allow template customization per goal

### 6.3 Analytics Dashboard
- [ ] Track conversion rates
- [ ] Show goal completion stats
- [ ] Visualize agent performance

### 6.4 Multi-Agent Coordination
- [ ] Support multiple concurrent goals
- [ ] Coordinate between agents
- [ ] Implement priority queue

---

## Quick Wins (Low Effort, High Impact)

1. **Add logging** (30 min)
   - Quick visibility into agent decisions

2. **Add /plugin/reset endpoint** (15 min)
   - Easy way to reset agent state for testing

3. **Add timestamp tracking** (15 min)
   - Track when goal was created, when completed

4. **Add goal validation** (30 min)
   - Reject empty or invalid goals

5. **Add rate limiting** (1 hour)
   - Prevent abuse in production

---

## Testing Strategy

### Unit Tests
- [ ] Test agent state transitions
- [ ] Test event handlers
- [ ] Test message generation

### Integration Tests
- [ ] Test full API flow
- [ ] Test with Redis
- [ ] Test with PostgreSQL

### Load Tests
- [ ] Test concurrent requests
- [ ] Test multiple agents
- [ ] Measure response times

---

## Documentation Improvements

- [ ] Add API documentation (OpenAPI/Swagger)
- [ ] Add deployment guide
- [ ] Add troubleshooting guide
- [ ] Record demo video
- [ ] Create architecture diagrams

---

## Metrics to Track

- Goals created
- Goals completed
- Average time to completion
- Success rate
- Message response rate
- Human intervention rate
- System uptime
- Error rate

---

## Questions to Resolve

1. How should we handle goal timeouts?
2. What defines a "successful" outcome?
3. How do we handle multiple contact attempts to same person?
4. Should we support goal prioritization?
5. How do we handle external calendar/scheduling integration?

---

## Resources Needed

- Redis instance (local or cloud)
- PostgreSQL instance (local or cloud)
- OpenAI API key (for message generation)
- Hosting platform (Railway, Fly.io, AWS, etc.)

---

## Timeline Estimate

| Phase | Duration | Dependencies |
|-------|----------|--------------|
| Phase 1 | 1 week | Redis, PostgreSQL |
| Phase 2 | 2 weeks | LLM API |
| Phase 3 | 1 week | None |
| Phase 4 | 1 week | Docker, Cloud hosting |
| Phase 5 | 2 weeks | Frai SDK docs |
| Phase 6 | 4+ weeks | Analytics tools |

**Total: ~10-12 weeks for full implementation**

---

## Notes

- Prioritize based on hackathon demo needs
- Get feedback from Frai team on integration points
- Consider security implications before production
- Keep architecture simple and extensible
