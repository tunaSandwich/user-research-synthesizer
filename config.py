from pydantic_settings import BaseSettings
from pathlib import Path
import json
from typing import Dict, Any


class Settings(BaseSettings):
    anthropic_api_key: str
    fathom_webhook_secret: str = ""
    data_dir: Path = Path("data")
    interviews_dir: Path = Path("interviews")
    outputs_dir: Path = Path("user-research-outputs")
    
    class Config:
        env_file = ".env"
        extra = "ignore"  # Ignore extra fields in .env file


def load_initiatives() -> Dict[str, Any]:
    """Load config.json, return initiatives dict"""
    config_path = Path("config.json")
    if not config_path.exists():
        return {
            "initiatives": {"general": {"name": "General Research", "description": "Miscellaneous user research interviews"}},
            "default_initiative": "general"
        }
    
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        return config
    except json.JSONDecodeError:
        # Return default config if JSON is malformed
        return {
            "initiatives": {"general": {"name": "General Research", "description": "Miscellaneous user research interviews"}},
            "default_initiative": "general"
        }


def detect_initiative(meeting_title: str, config: Dict[str, Any]) -> str:
    """Detect initiative from meeting title using prefix matching"""
    title_lower = meeting_title.lower()
    initiatives = config.get("initiatives", {})
    
    for key in initiatives:
        if f"[{key}]" in title_lower or key in title_lower:
            return key
    
    return config.get("default_initiative", "general")


settings = Settings()