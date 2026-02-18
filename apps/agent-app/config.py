"""
Configuration loader for the secure agent app.
Never hardcode secrets - load from environment.
"""

import os
from typing import Optional


class Config:
    """Agent app configuration."""

    # API Configuration
    API_KEY = os.getenv("API_KEY")
    API_NAME = os.getenv("API_NAME", "agent")

    # Security - Rate Limiting
    RATE_LIMIT_PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "30"))
    RATE_LIMIT_PER_HOUR = int(os.getenv("RATE_LIMIT_PER_HOUR", "500"))
    RATE_LIMIT_PER_DAY = int(os.getenv("RATE_LIMIT_PER_DAY", "5000"))

    # Security - Input Validation
    MAX_INPUT_LENGTH = int(os.getenv("MAX_INPUT_LENGTH", "10000"))
    MAX_OUTPUT_LENGTH = int(os.getenv("MAX_OUTPUT_LENGTH", "5000"))

    # Security - Content Filtering
    FILTER_PII = os.getenv("FILTER_PII", "true").lower() == "true"
    MASK_PII = os.getenv("MASK_PII", "true").lower() == "true"
    BLOCK_HARMFUL_CONTENT = os.getenv("BLOCK_HARMFUL_CONTENT", "true").lower() == "true"

    # Agent - Conversation Memory
    MAX_MEMORY_TURNS = int(os.getenv("MAX_MEMORY_TURNS", "20"))
    ENABLE_TOOLS = os.getenv("ENABLE_TOOLS", "true").lower() == "true"
    DEFAULT_TOOLS = os.getenv("DEFAULT_TOOLS", "calculator,search,information,time").split(",")

    # Agent - Streaming
    TOKEN_DELAY = float(os.getenv("TOKEN_DELAY", "0.02"))  # Delay between tokens in ms

    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_DIR = os.getenv("LOG_DIR", "./logs")
    LOG_USER_ACTIONS = os.getenv("LOG_USER_ACTIONS", "true").lower() == "true"
    LOG_API_CALLS = os.getenv("LOG_API_CALLS", "true").lower() == "true"

    # Application
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"
    ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
    AGENT_NAME = os.getenv("AGENT_NAME", "SecureAgent")

    @classmethod
    def validate(cls) -> bool:
        """
        Validate required configuration.

        Returns:
            True if configuration is valid
        """
        if not cls.API_KEY:
            raise ValueError("API_KEY environment variable is required")
        return True

    @classmethod
    def get_summary(cls) -> dict:
        """Get configuration summary (exclude sensitive values)."""
        return {
            "api_name": cls.API_NAME,
            "agent_name": cls.AGENT_NAME,
            "environment": cls.ENVIRONMENT,
            "debug": cls.DEBUG,
            "rate_limits": {
                "per_minute": cls.RATE_LIMIT_PER_MINUTE,
                "per_hour": cls.RATE_LIMIT_PER_HOUR,
                "per_day": cls.RATE_LIMIT_PER_DAY,
            },
            "memory": {
                "max_turns": cls.MAX_MEMORY_TURNS,
                "enable_tools": cls.ENABLE_TOOLS,
                "available_tools": cls.DEFAULT_TOOLS,
            },
            "security": {
                "filter_pii": cls.FILTER_PII,
                "mask_pii": cls.MASK_PII,
                "block_harmful_content": cls.BLOCK_HARMFUL_CONTENT,
                "max_input_length": cls.MAX_INPUT_LENGTH,
                "max_output_length": cls.MAX_OUTPUT_LENGTH,
            },
            "streaming": {
                "token_delay": cls.TOKEN_DELAY,
            },
            "logging": {
                "log_level": cls.LOG_LEVEL,
                "log_user_actions": cls.LOG_USER_ACTIONS,
                "log_api_calls": cls.LOG_API_CALLS,
            }
        }
