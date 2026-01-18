"""
model_config.py

Centralized configuration for LLM and embedding models.
Models should be swappable without touching agent logic.
"""

# =========================
# LLM CONFIGURATION
# =========================

# Hugging Face causal LLM for reasoning
MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct"

# Generation parameters
MAX_NEW_TOKENS = 300
TEMPERATURE = 0.3

# Optional safety / determinism controls
TOP_P = 0.9
DO_SAMPLE = True


# =========================
# EMBEDDING CONFIGURATION
# =========================

# SentenceTransformer model for memory & similarity
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"


# =========================
# DECISION THRESHOLDS
# =========================

# Minimum confidence required to ACT
ACT_CONFIDENCE_THRESHOLD = 0.6
