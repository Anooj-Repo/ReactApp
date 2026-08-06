import os
import yaml
from pathlib import Path
from typing import Any, Dict
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent.parent
CONFIG_PATH = BASE_DIR / "config.yaml"

def load_yaml_config() -> Dict[str, Any]:
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, "r") as f:
            return yaml.safe_load(f) or {}
    return {}

_yaml_config = load_yaml_config()

class Settings(BaseSettings):
    APP_NAME: str = _yaml_config.get("app", {}).get("name", "ABC Bank Enterprise Platform")
    APP_VERSION: str = _yaml_config.get("app", {}).get("version", "1.0.0")
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", _yaml_config.get("app", {}).get("environment", "development"))
    DEBUG: bool = _yaml_config.get("app", {}).get("debug", True)

    SECRET_KEY: str = os.getenv("SECRET_KEY", _yaml_config.get("security", {}).get("jwt_secret_key", "secret"))
    JWT_ALGORITHM: str = _yaml_config.get("security", {}).get("jwt_algorithm", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = _yaml_config.get("security", {}).get("access_token_expire_minutes", 60)

    DATABASE_URL: str = os.getenv("DATABASE_URL", _yaml_config.get("database", {}).get("url", "sqlite:///./abc_bank.db"))
    
    AUTO_APPROVE_MAX_RISK: float = _yaml_config.get("risk_thresholds", {}).get("auto_approve_max_risk", 25.0)
    AUTO_APPROVE_MIN_CONFIDENCE: float = _yaml_config.get("risk_thresholds", {}).get("auto_approve_min_confidence", 85.0)
    AUTO_BLOCK_MIN_RISK: float = _yaml_config.get("risk_thresholds", {}).get("auto_block_min_risk", 85.0)
    HITL_REQUIRED_MIN_CONFIDENCE: float = _yaml_config.get("risk_thresholds", {}).get("hitl_required_min_confidence", 85.0)

    MCP_HOST: str = os.getenv("MCP_HOST", _yaml_config.get("mcp", {}).get("host", "127.0.0.1"))
    MCP_PORT: int = int(os.getenv("MCP_PORT", _yaml_config.get("mcp", {}).get("port", 8001)))
    MCP_API_KEY: str = os.getenv("MCP_API_KEY", _yaml_config.get("mcp", {}).get("api_key", "abc-mcp-enterprise-secret-key-2026"))

    DEFAULT_ADMIN_EMAIL: str = _yaml_config.get("default_admin", {}).get("email", "admin@abcbank.com")
    DEFAULT_ADMIN_PASSWORD: str = _yaml_config.get("default_admin", {}).get("password", "AdminPassword123!")
    DEFAULT_ADMIN_NAME: str = _yaml_config.get("default_admin", {}).get("full_name", "Operations Admin Analyst")

    DEFAULT_USER_EMAIL: str = _yaml_config.get("default_user", {}).get("email", "customer@abcbank.com")
    DEFAULT_USER_PASSWORD: str = _yaml_config.get("default_user", {}).get("password", "CustomerPassword123!")
    DEFAULT_USER_NAME: str = _yaml_config.get("default_user", {}).get("full_name", "Jane Customer")

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
