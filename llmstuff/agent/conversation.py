"""
conversation.py

Core decision engine for the autonomous outbound agent.
This module advises the orchestrator on what action to take next.
"""

from typing import Dict, Any, List

from agent.prompt_builder import build_decision_prompt
from llm.hf_client import call_llm
from llm.embedding_store import retrieve

import json


def decide_next_action(
    goal: str,
    signals: Dict[str, Any],
    state: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Determines the next best action (ACT / WAIT / STOP)
    based on goal, signals, and agent state.

    This function MUST fail safely.
    """

    # Retrieve relevant memory for context (best-effort)
    try:
        memory_hits = retrieve(goal)
        memory = [m[0] for m in memory_hits] if memory_hits else []
    except Exception:
        memory = []

    # Build constrained decision prompt
    prompt = build_decision_prompt(
        goal=goal,
        signals=signals,
        state=state,
        memory=memory,
    )

    # Call LLM reasoning component
    try:
        raw_response = call_llm(prompt)
    except Exception:
        return _safe_wait("LLM call failed")

    # Parse and validate response
    return _parse_decision(raw_response)


def _parse_decision(raw_response: str) -> Dict[str, Any]:
    """
    Parses and validates LLM output.
    Defaults to WAIT if output is invalid or unsafe.
    """

    try:
        decision = json.loads(raw_response)
    except json.JSONDecodeError:
        return _safe_wait("Invalid JSON from LLM")

    # Required fields
    required_keys = {"action", "confidence", "rationale", "risk_flags"}
    if not required_keys.issubset(decision.keys()):
        return _safe_wait("Missing required fields")

    action = decision.get("action")
    confidence = decision.get("confidence")

    # Validate action
    if action not in {"ACT", "WAIT", "STOP"}:
        return _safe_wait("Invalid action value")

    # Validate confidence
    if not isinstance(confidence, (int, float)) or not (0.0 <= confidence <= 1.0):
        return _safe_wait("Invalid confidence score")

    # Enforce conservative bias
    if action == "ACT" and confidence < 0.6:
        return _safe_wait("Confidence below ACT threshold")

    return {
        "action": action,
        "confidence": float(confidence),
        "rationale": str(decision.get("rationale", "")),
        "risk_flags": decision.get("risk_flags", []),
    }


def _safe_wait(reason: str) -> Dict[str, Any]:
    """
    Default safe response when uncertainty or errors occur.
    """

    return {
        "action": "WAIT",
        "confidence": 0.0,
        "rationale": f"Deferred decision: {reason}",
        "risk_flags": ["uncertainty"],
    }
