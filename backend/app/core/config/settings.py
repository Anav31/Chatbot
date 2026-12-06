import os
from pathlib import Path
from dotenv import load_dotenv


# Backend root directory
BASE_DIR = Path(__file__).resolve().parents[3]

# Load environment variables
load_dotenv(BASE_DIR / ".env", override=False)


class Settings:

    # Application Configuration
    APP_ENV = os.getenv("APP_ENV", "development")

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

    # Configuration Validation
    def __init__(self):

        if not self.DATABASE_URL:
            raise RuntimeError(
                "DATABASE_URL environment variable is missing."
            )


settings = Settings()