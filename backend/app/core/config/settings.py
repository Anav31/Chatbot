import os
from pathlib import Path
from dotenv import load_dotenv
from urllib.parse import urlsplit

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
        "LLM_MODEL",
        "phi3:mini"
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