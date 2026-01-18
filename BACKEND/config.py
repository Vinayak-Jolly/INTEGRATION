"""Configuration management for Outbound Machine."""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration."""
    
    # Database
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "postgresql://outbound:outbound@localhost:5432/outbound_machine"
    )
    
    # Redis
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # Agent Configuration
    MAX_MESSAGES = int(os.getenv("MAX_MESSAGES", "10"))
    AGENT_TIMEOUT = int(os.getenv("AGENT_TIMEOUT", "300"))  # seconds
    
    # Plugin
    PLUGIN_VERSION = "0.1.0"
    PLUGIN_NAME = "Outbound Machine"


config = Config()
