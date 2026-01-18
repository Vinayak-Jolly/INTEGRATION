"""
prompt_builder.py

Builds constrained, decision-focused prompts for the autonomous outbound agent.
This file is responsible ONLY for shaping the LLM's thinking, not making decisions.
"""

from typing import Dict, List, Any


def build_decision_prompt(
    goal: str,
    signals: Dict[str, Any],
    state: Dict[str, Any],
    memory: List[str],
) -> str:
    """
    Builds a prompt that asks the LLM to recommend ACT / WAIT / STOP
    with confidence and rationale.

    The LLM is treated as a reasoning assistant, not the decision-maker.
    """

    return f"""
You are an autonomous outbound decision assistant.

Your task is to recommend ONE action based on the provided goal, signals,
and system state. You must be conservative and prefer WAIT over risky action.

====================
GOAL
====================
{goal}

====================
CURRENT SIGNALS
====================
{signals}

====================
AGENT STATE
====================
{state}

====================
RELEVANT MEMORY
====================
{memory}

====================
INSTRUCTIONS
====================
1. Decide exactly ONE action:
   - ACT   (proceed with outbound action)
   - WAIT  (insufficient confidence or timing)
   - STOP  (further action adds no value or risk is high)

2. Be explicit about uncertainty.
3. Avoid assumptions not grounded in signals.
4. Treat inaction as a valid and often optimal choice.

====================
OUTPUT FORMAT (STRICT JSON)
====================
Return ONLY valid JSON in this format:

{{
  "action": "ACT | WAIT | STOP",
  "confidence": <float between 0.0 and 1.0>,
  "rationale": "<short explanation grounded in signals>",
  "risk_flags": ["list of potential risks or empty list"]
}}

Do not include markdown.
Do not include commentary outside JSON.
"""
