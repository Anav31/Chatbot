import logging
import requests

from app.core.config.settings import settings


logger = logging.getLogger(__name__)


class OllamaService:

    MODEL_NAME = settings.LLM_MODEL

    API_URL = (
        f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/generate"
    )

    @staticmethod
    def generate_response(prompt: str):

        try:

            response = requests.post(
                OllamaService.API_URL,
                json={
                    "model": OllamaService.MODEL_NAME,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=120
            )

            response.raise_for_status()

            return response.json().get(
                "response", ""
            ).strip()

        except Exception as e:

            logger.error(
                "Ollama inference failed: %s",
                type(e).__name__
            )

            return ""