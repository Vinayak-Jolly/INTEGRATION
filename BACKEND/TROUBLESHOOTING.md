# 🔧 Troubleshooting Guide

## Common Issues and Solutions

### 1. Server Won't Start

**Error:** `ModuleNotFoundError: No module named 'fastapi'`

**Solution:**
```bash
pip install -r requirements.txt
```

**Error:** `Address already in use`

**Solution:**
Port 8000 is already taken. Either stop the other process or use a different port:
```bash
python -m uvicorn main:app --reload --port 8001
```

---

### 2. Import Errors

**Error:** `ImportError: cannot import name 'OutboundAgent'`

**Solution:**
Make sure you're running from the project root directory:
```bash
cd C:\Users\vinay\outbound-machine
python -m uvicorn main:app --reload
```

**Error:** `ModuleNotFoundError: No module named 'models'`

**Solution:**
The project structure must be intact. Verify all directories exist:
```bash
ls agent
ls models
ls plugin_api
```

---

### 3. API Not Responding

**Symptom:** Curl or browser requests hang or timeout

**Check 1:** Is the server running?
```bash
# You should see "Uvicorn running on..." in the terminal
```

**Check 2:** Is it listening on the right port?
```bash
curl http://127.0.0.1:8000/
```

**Check 3:** Is there a firewall blocking the port?
```powershell
# Windows: Check Windows Firewall settings
```

---

### 4. Agent Not Responding Correctly

**Symptom:** Agent returns `"action": "none"` when it shouldn't

**Debug Steps:**

1. Check agent status:
```bash
curl http://127.0.0.1:8000/plugin/status
```

2. Verify goal was set:
- Goal should not be `null`
- State should be `"planning"` after goal is set

3. Try resetting by restarting the server (state is in-memory)

**Symptom:** Agent stuck in a state

**Solution:**
Currently, state is in-memory. Restart the server:
```bash
# Ctrl+C in terminal
python -m uvicorn main:app --reload
```

---

### 5. Test Script Issues

**Error (PowerShell):** `test_api.ps1` won't run

**Solution:**
PowerShell execution policy might be blocking scripts:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\test_api.ps1
```

**Error:** curl command not found

**Solution:**
On older Windows versions, use `Invoke-RestMethod` instead (see `test_api.ps1` for examples).

---

### 6. Swagger UI Issues

**Symptom:** Swagger UI at `/docs` shows errors

**Solution:**
This is usually due to malformed Pydantic models. Check:
```bash
python -c "from models.events import *; print('Models OK')"
```

**Symptom:** `/docs` returns 404

**Solution:**
Make sure you're accessing the correct URL:
```
http://127.0.0.1:8000/docs  ✅
http://localhost:8000/docs  ✅ (same as above)
```

---

### 7. Event Handling Issues

**Symptom:** `goal_created` event is ignored

**Debug:**
Check the request body format:
```bash
# CORRECT ✅
curl -X POST http://127.0.0.1:8000/plugin/handle_event \
  -H "Content-Type: application/json" \
  -d '{"type": "goal_created", "goal": "Hire backend intern"}'

# WRONG ❌ (missing type)
curl -X POST http://127.0.0.1:8000/plugin/handle_event \
  -H "Content-Type: application/json" \
  -d '{"goal": "Hire backend intern"}'
```

**Symptom:** Events return `"status": "ignored"`

**Cause:** Unknown event type. Current supported types:
- `goal_created`
- `tick`

---

### 8. Python Version Issues

**Error:** `SyntaxError` or type hint errors

**Solution:**
Ensure you're using Python 3.11+:
```bash
python --version
# Should show: Python 3.11.x or higher
```

If you have multiple Python versions:
```bash
python3.11 -m uvicorn main:app --reload
```

---

### 9. Windows-Specific Issues

**Error:** Line ending issues (CRLF vs LF)

**Solution:**
This shouldn't affect functionality, but if you see `\r` characters:
```bash
# In git:
git config core.autocrlf true
```

**Error:** Path issues with backslashes

**Solution:**
Python handles both `/` and `\`, but if you see path errors, use raw strings:
```python
path = r"C:\Users\vinay\outbound-machine"
```

---

### 10. State Not Persisting

**Expected Behavior:**
Currently, state is **NOT** persistent. When you restart the server, all state is lost.

**Workaround:**
This is by design for the MVP. To add persistence, follow Phase 1 in `ROADMAP.md`.

---

## Debug Mode

To see more detailed logs, run with debug logging:

```python
# Add to main.py temporarily
import logging
logging.basicConfig(level=logging.DEBUG)
```

Or use uvicorn's log level:
```bash
python -m uvicorn main:app --reload --log-level debug
```

---

## Verification Checklist

Before reporting an issue, verify:

- [ ] Python 3.11+ installed
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Running from project root directory
- [ ] Port 8000 not in use
- [ ] No import errors when running `python test_agent.py`
- [ ] Server starts without errors

---

## Getting Help

### Check Logs
Look at the terminal where `uvicorn` is running for error messages.

### Test Components Individually

1. **Test agent logic:**
```bash
python test_agent.py
```

2. **Test imports:**
```bash
python -c "from plugin_api.app import app; print('OK')"
```

3. **Test server:**
```bash
curl http://127.0.0.1:8000/
```

### Enable Verbose Output

```bash
# Run with verbose uvicorn logging
python -m uvicorn main:app --reload --log-level debug
```

---

## Known Limitations

1. **In-Memory State**: State is lost on server restart
2. **Single Agent**: Only one goal can be active at a time
3. **No Authentication**: Anyone can send events
4. **No Persistence**: No database or Redis yet
5. **Simple Logic**: Agent logic is basic state machine

These are intentional for the MVP. See `ROADMAP.md` for planned improvements.

---

## Still Stuck?

1. Check `STATUS.md` for current project state
2. Check `ARCHITECTURE.md` for system design
3. Review `QUICKSTART.md` for basic setup
4. Read through `README.md` for full documentation

If you've found a bug, document:
- Error message (full text)
- Steps to reproduce
- Expected vs actual behavior
- Output of `python --version`
- Operating system
