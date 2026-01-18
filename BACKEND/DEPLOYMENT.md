# Outbound Machine - Deployment Guide

## Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- PostgreSQL 15+ (if running locally without Docker)
- Redis 7+ (if running locally without Docker)

## Quick Start with Docker

### 1. Build and Start Services

```bash
docker-compose up --build
```

This will start:
- PostgreSQL database on port 5432
- Redis on port 6379
- Outbound Machine API on port 8000

### 2. Verify Services

Check health:
```bash
curl http://localhost:8000/plugin/health
```

### 3. Test the Plugin

Set a goal:
```bash
curl -X POST http://localhost:8000/plugin/handle_event \
  -H "Content-Type: application/json" \
  -d '{"type": "goal_created", "goal": "Find 10 qualified leads for SaaS product"}'
```

Trigger agent tick:
```bash
curl -X POST http://localhost:8000/plugin/handle_event \
  -H "Content-Type: application/json" \
  -d '{"type": "tick"}'
```

Check status:
```bash
curl http://localhost:8000/plugin/status
```

## Local Development Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and update values:

```bash
cp .env.example .env
```

### 3. Start Database Services

```bash
docker-compose up postgres redis
```

### 4. Run Migrations

```bash
alembic upgrade head
```

### 5. Start the Application

```bash
uvicorn plugin_api.app:app --reload --port 8000
```

## Database Migrations

### Create a New Migration

```bash
alembic revision --autogenerate -m "description of changes"
```

### Apply Migrations

```bash
alembic upgrade head
```

### Rollback Migration

```bash
alembic downgrade -1
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://outbound:outbound@localhost:5432/outbound_machine` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `MAX_MESSAGES` | Max outreach messages per goal | `10` |
| `AGENT_TIMEOUT` | Agent operation timeout (seconds) | `300` |

## Architecture Overview

```
┌─────────────┐
│   Frai      │
│   System    │
└─────┬───────┘
      │
      │ HTTP Events (goal_created, tick)
      │
┌─────▼──────────────────────────────────┐
│     FastAPI Plugin Service             │
│  (/plugin/init, /health, /handle_event)│
└─────┬──────────────────────┬───────────┘
      │                      │
      │                      │
┌─────▼─────────┐      ┌────▼──────────┐
│  PostgreSQL   │      │     Redis     │
│   Database    │      │  Task Queue   │
│               │      │               │
│ - Agent State │      │ - Tasks       │
│ - Goals       │      │ - Pub/Sub     │
│ - Messages    │      │ - Cache       │
│ - Outcomes    │      └───────────────┘
└───────────────┘
```

## API Endpoints

### Plugin Endpoints (Frai-compatible)

- `POST /plugin/init` - Initialize plugin
- `GET /plugin/health` - Health check
- `POST /plugin/handle_event` - Handle Frai events

### Status Endpoints

- `GET /plugin/status?agent_id=default` - Get agent status
- `GET /` - Root endpoint

## Monitoring

### Check Database Connection

```bash
docker exec -it outbound-postgres psql -U outbound -d outbound_machine -c "SELECT COUNT(*) FROM agent_states;"
```

### Check Redis Queue

```bash
docker exec -it outbound-redis redis-cli LLEN outbound_machine:tasks
```

### View Logs

```bash
docker-compose logs -f app
```

## Production Deployment

### Security Considerations

1. **Change default passwords** in docker-compose.yml
2. **Use environment secrets** for DATABASE_URL and REDIS_URL
3. **Enable SSL/TLS** for database connections
4. **Add authentication** to API endpoints
5. **Rate limiting** on public endpoints

### Scaling

- Use managed PostgreSQL (AWS RDS, Google Cloud SQL)
- Use managed Redis (AWS ElastiCache, Redis Cloud)
- Run multiple app instances behind load balancer
- Use Kubernetes for orchestration

### Example Kubernetes Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: outbound-machine
spec:
  replicas: 3
  selector:
    matchLabels:
      app: outbound-machine
  template:
    metadata:
      labels:
        app: outbound-machine
    spec:
      containers:
      - name: app
        image: outbound-machine:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: outbound-secrets
              key: database-url
        - name: REDIS_URL
          valueFrom:
            secretKeyRef:
              name: outbound-secrets
              key: redis-url
```

## Troubleshooting

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# Test connection
docker exec -it outbound-postgres psql -U outbound -d outbound_machine
```

### Redis Connection Issues

```bash
# Check if Redis is running
docker ps | grep redis

# Test connection
docker exec -it outbound-redis redis-cli ping
```

### Application Won't Start

1. Check logs: `docker-compose logs app`
2. Verify environment variables are set
3. Ensure database migrations have run
4. Check port 8000 is not in use

## Support

For issues and questions, check:
- TROUBLESHOOTING.md
- ARCHITECTURE.md
- GitHub Issues
