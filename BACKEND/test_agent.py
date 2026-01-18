"""Quick test to verify agent decision logic."""
from agent.orchestrator import OutboundAgent

agent = OutboundAgent()

print("=== Test 1: No goal set ===")
result = agent.decide_next()
print(f"Action: {result['action']}, Reason: {result['reason']}")

print("\n=== Test 2: Set goal ===")
agent.set_goal("Hire backend intern")
print(f"State after goal: {agent.state}")

print("\n=== Test 3: First tick (planning → outreach) ===")
result = agent.decide_next()
print(f"Action: {result['action']}, Content: {result.get('content')}")
print(f"State: {agent.state}")

print("\n=== Test 4: Second tick (outreach) ===")
result = agent.decide_next()
print(f"Action: {result['action']}, Messages sent: {result.get('messages_sent')}")

print("\n=== Test 5: Third tick (outreach) ===")
result = agent.decide_next()
print(f"Action: {result['action']}, Messages sent: {result.get('messages_sent')}")

print("\n=== Test 6: Fourth tick (should complete) ===")
result = agent.decide_next()
print(f"Action: {result['action']}, Outcome: {result.get('outcome')}")
print(f"State: {agent.state}")

print("\n✅ Agent lifecycle test complete!")
