"""
Configuration management for Fillit.
Loads settings from environment variables and provides defaults.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from project root
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)


class Config:
    """Application configuration."""
    
    # API Keys
    GROQ_API_KEY: str = os.getenv('GROQ_API_KEY', '')
    
    # LLM Settings
    LLM_MODEL: str = 'llama-3.1-8b-instant'
    LLM_MAX_TOKENS: int = 50  # Keep completions short
    LLM_TEMPERATURE: float = 0.7  # Balanced creativity
    
    # Hotkeys (using pynput key names)
    HOTKEY_TRIGGER: tuple = ('<ctrl>', '<space>')  # Trigger completion
    HOTKEY_ACCEPT: tuple = ('<ctrl>', '<right>')   # Accept suggestion
    HOTKEY_DISMISS: str = '<esc>'                   # Dismiss suggestion
    
    # Overlay Styling
    OVERLAY_FONT_FAMILY: str = 'Segoe UI'
    OVERLAY_FONT_SIZE: int = 11
    OVERLAY_TEXT_COLOR: str = 'rgba(255, 0, 0, 1.0)'
    OVERLAY_BACKGROUND: str = 'rgba(255, 255, 0, 0.9)'  # Yellow for visibility
    OVERLAY_OFFSET_X: int = 0  # Horizontal offset from caret position
    OVERLAY_OFFSET_Y: int = -3  # Vertical offset (negative = up)
    
    # Behavior
    DISMISS_ON_TYPING: bool = True  # Dismiss suggestion when user types
    AUTO_TRIGGER_ENABLED: bool = True  # Auto-trigger after typing pause
    AUTO_TRIGGER_DELAY_MS: int = 100  # Delay in milliseconds (1 second)
    
    @classmethod
    def validate(cls) -> list[str]:
        """Validate configuration and return list of errors."""
        errors = []
        if not cls.GROQ_API_KEY:
            errors.append('GROQ_API_KEY is not set. Please add it to your .env file.')
        return errors


# Singleton instance
config = Config()
