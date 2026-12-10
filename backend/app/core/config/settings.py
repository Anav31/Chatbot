import os
from pathlib import Path
from dotenv import load_dotenv
from urllib.parse import urlsplit
import re
# Backend root directory
BASE_DIR = Path(__file__).resolve().parents[3]

# Load environment variables
load_dotenv(BASE_DIR / ".env", override=False)


class Settings:

    # Application Configuration
    APP_ENV = os.getenv(
        "APP_ENV", "development"
    ).strip().lower()

    DEBUG = os.getenv("DEBUG", "false").lower() == "true"

    # Knowledge Base Configuration
    KB_PATH = BASE_DIR / "app" / "knowledge_base" / "processed"
    
    # Database Configuration
    DATABASE_URL = os.getenv("DATABASE_URL")

    ADMIN_API_KEY = os.getenv("ADMIN_API_KEY", "")

    # Ollama Configuration
    OLLAMA_BASE_URL = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434"
    )

    LLM_MODEL = os.getenv(
        "LLM_MODEL", "qwen2.5:1.5b"
    )
    # Embedding Configuration
    EMBEDDING_MODEL = os.getenv(
        "EMBEDDING_MODEL",
        "all-MiniLM-L6-v2"
    )

    

    # Frontend and CORS Configuration
    ALLOWED_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "ALLOWED_ORIGINS",
            "http://localhost:5173"
        ).split(",")
        if origin.strip()
    ]

    LLM_CONNECT_TIMEOUT = int(
        os.getenv("LLM_CONNECT_TIMEOUT", "5")
    )

    LLM_READ_TIMEOUT = int(
        os.getenv("LLM_READ_TIMEOUT", "60")
    )

    LLM_MAX_TOKENS = int(
        os.getenv("LLM_MAX_TOKENS", "128")
    )

    LLM_TEMPERATURE = float(
        os.getenv("LLM_TEMPERATURE", "0.1")
    )

    LLM_KEEP_ALIVE = os.getenv(
        "LLM_KEEP_ALIVE", "30m"
    ).strip()

    LLM_CONTEXT_WINDOW = int(
        os.getenv("LLM_CONTEXT_WINDOW", "4096")
    )

    RAG_MAX_CONTEXT_CHARS = int(
        os.getenv("RAG_MAX_CONTEXT_CHARS", "6000")
    )

    MAX_REQUEST_SIZE = int(
        os.getenv("MAX_REQUEST_SIZE", "16384")
    )

    CHAT_RATE_LIMIT = int(
        os.getenv("CHAT_RATE_LIMIT", "15")
    )

    LEAD_RATE_LIMIT = int(
        os.getenv("LEAD_RATE_LIMIT", "5")
    )

    RATE_LIMIT_WINDOW = int(
        os.getenv("RATE_LIMIT_WINDOW", "60")
    )
    LLM_MAX_CONCURRENT_REQUESTS = int(
        os.getenv("LLM_MAX_CONCURRENT_REQUESTS", "1")
    )
    LOG_LEVEL = os.getenv(
        "LOG_LEVEL", "INFO"
    ).strip().upper()

    # Configuration Validation
    def __init__(self):

        if self.APP_ENV not in {
            "development",
            "testing",
            "staging",
            "production"
        }:
            raise RuntimeError(
                "Invalid APP_ENV configuration."
            )

        if any(value <= 0 for value in (
            self.LLM_CONNECT_TIMEOUT,
            self.LLM_READ_TIMEOUT,
            self.LLM_MAX_TOKENS,
            self.LLM_CONTEXT_WINDOW,
            self.RAG_MAX_CONTEXT_CHARS
        )):
            raise ValueError(
                "LLM and RAG configuration values must be positive."
            )

        if self.LLM_MAX_TOKENS >= self.LLM_CONTEXT_WINDOW:
            raise ValueError(
                "LLM_MAX_TOKENS must be smaller than LLM_CONTEXT_WINDOW."
            )

        if not 0.0 <= self.LLM_TEMPERATURE <= 1.0:
            raise ValueError(
                "LLM_TEMPERATURE must be between 0.0 and 1.0."
            )

        if not re.fullmatch(
            r"(?:0|-1|[1-9]\d*[smh])",
            self.LLM_KEEP_ALIVE
        ):
            raise ValueError(
                "LLM_KEEP_ALIVE must be a valid duration, "
                "such as 30m, 1h, 0 or -1."
            )

        if not self.DATABASE_URL:
            raise RuntimeError(
                "DATABASE_URL environment variable is missing."
            )

        if (
            len(self.ADMIN_API_KEY) < 32
            or self.ADMIN_API_KEY == "your_secure_admin_api_key"
        ):
            raise RuntimeError(
                "A secure ADMIN_API_KEY must be configured."
            )

        if not self.ALLOWED_ORIGINS:
            raise RuntimeError(
                "At least one allowed origin must be configured."
            )

        if min(
            self.MAX_REQUEST_SIZE,
            self.CHAT_RATE_LIMIT,
            self.LEAD_RATE_LIMIT,
            self.RATE_LIMIT_WINDOW
        ) <= 0:
            raise RuntimeError(
                "Request security limits must be positive."
            )

        if self.LOG_LEVEL not in {
            "INFO",
            "WARNING",
            "ERROR",
            "CRITICAL"
        }:
            raise RuntimeError(
                "Invalid LOG_LEVEL configuration."
            )

        if (
            self.APP_ENV in {"staging", "production"}
            and self.DEBUG
        ):
            raise RuntimeError(
                "Debug mode is not permitted in production."
            )

        if self.LLM_MAX_CONCURRENT_REQUESTS <= 0:
            raise ValueError(
                "LLM_MAX_CONCURRENT_REQUESTS must be positive."
            )

        for origin in self.ALLOWED_ORIGINS:

            parsed = urlsplit(origin)

            if (
                "*" in origin
                or parsed.scheme not in ("http", "https")
                or not parsed.hostname
                or parsed.path
                or parsed.query
                or parsed.fragment
                or parsed.username is not None
                or parsed.password is not None
            ):
                raise RuntimeError(
                    "Invalid CORS origin configuration."
                )

            if (
                self.APP_ENV in {"staging", "production"}
                and parsed.scheme != "https"
            ):
                raise RuntimeError(
                    "Production CORS origins must use HTTPS."
                )

settings = Settings()