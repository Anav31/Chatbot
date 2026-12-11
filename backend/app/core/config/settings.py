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

    # Administrator Authentication Configuration
    ADMIN_AUTH_ENABLED = os.getenv(
        "ADMIN_AUTH_ENABLED", "false"
    ).strip().lower()

    ADMIN_USERNAME = os.getenv(
        "ADMIN_USERNAME", ""
    ).strip()

    ADMIN_PASSWORD_HASH = os.getenv(
        "ADMIN_PASSWORD_HASH", ""
    ).strip()

    ADMIN_SESSION_IDLE_TIMEOUT = int(
        os.getenv("ADMIN_SESSION_IDLE_TIMEOUT", "1800")
    )

    ADMIN_SESSION_MAX_AGE = int(
        os.getenv("ADMIN_SESSION_MAX_AGE", "28800")
    )

    ADMIN_LOGIN_RATE_LIMIT = int(
        os.getenv("ADMIN_LOGIN_RATE_LIMIT", "5")
    )

    ADMIN_MAX_SESSIONS = int(
        os.getenv("ADMIN_MAX_SESSIONS", "20")
    )

    ADMIN_MAX_CONCURRENT_LOGINS = int(
        os.getenv("ADMIN_MAX_CONCURRENT_LOGINS", "1")
    )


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

    ADMIN_ALLOWED_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "ADMIN_ALLOWED_ORIGINS",
            "http://localhost:5173",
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
        # Administrator Authentication Validation
        if self.ADMIN_AUTH_ENABLED not in {"true", "false"}:
            raise ValueError(
                "ADMIN_AUTH_ENABLED must be true or false."
            )

        self.ADMIN_AUTH_ENABLED = (
            self.ADMIN_AUTH_ENABLED == "true"
        )

        if min(
            self.ADMIN_SESSION_IDLE_TIMEOUT,
            self.ADMIN_SESSION_MAX_AGE,
            self.ADMIN_LOGIN_RATE_LIMIT,
            self.ADMIN_MAX_SESSIONS,
            self.ADMIN_MAX_CONCURRENT_LOGINS
        ) <= 0:
            raise ValueError(
                "Administrator security limits must be positive."
            )

        if (
            self.ADMIN_SESSION_IDLE_TIMEOUT
            > self.ADMIN_SESSION_MAX_AGE
        ):
            raise ValueError(
                "Administrator idle timeout must not exceed "
                "the maximum session lifetime."
            )

        if self.ADMIN_AUTH_ENABLED:

            if not re.fullmatch(
                r"[A-Za-z0-9_.-]{3,64}",
                self.ADMIN_USERNAME
            ):
                raise RuntimeError(
                    "A valid ADMIN_USERNAME must be configured."
                )

            if not self.ADMIN_PASSWORD_HASH.startswith(
                "$argon2id$"
            ):
                raise RuntimeError(
                    "A valid Argon2id ADMIN_PASSWORD_HASH "
                    "must be configured."
                )

            from argon2 import extract_parameters, Type
            from argon2.exceptions import InvalidHashError

            try:
                parameters = extract_parameters(
                    self.ADMIN_PASSWORD_HASH
                )
            except (InvalidHashError, ValueError):
                raise RuntimeError(
                    "Invalid administrator password hash."
                ) from None

            if (
                parameters.type != Type.ID
                or parameters.version != 19
                or parameters.memory_cost != 65536
                or parameters.time_cost != 3
                or parameters.parallelism != 2
                or parameters.hash_len != 32
                or parameters.salt_len != 16
            ):
                raise RuntimeError(
                    "Administrator password hash does not "
                    "match the required security configuration."
                )


        if not self.ALLOWED_ORIGINS:
            raise RuntimeError(
                "At least one allowed origin must be configured."
            )

        if not self.ADMIN_ALLOWED_ORIGINS:

            raise ValueError(
                "Administrator allowed origins must not be empty."
            )

        if not set(self.ADMIN_ALLOWED_ORIGINS).issubset(
            self.ALLOWED_ORIGINS
        ):

            raise ValueError(
                "Administrator origins must be included in allowed origins."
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