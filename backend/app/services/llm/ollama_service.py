import logging
import requests

from threading import BoundedSemaphore

from app.core.config.settings import settings


logger = logging.getLogger(__name__)


class OllamaService:

    MODEL_NAME = settings.LLM_MODEL

    API_URL = (
        f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/generate"
    )

    inference_semaphore = BoundedSemaphore(
        settings.LLM_MAX_CONCURRENT_REQUESTS
    )

    @staticmethod
    def generate_response(prompt: str):

        acquired = OllamaService.inference_semaphore.acquire(
            blocking=False
        )

        if not acquired:

            logger.warning(
                "LLM inference capacity reached."
            )

            return ""

        try:

            response = requests.post(
                OllamaService.API_URL,
                json={
                    "model": OllamaService.MODEL_NAME,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "num_predict": settings.LLM_MAX_TOKENS,
                        "num_ctx": settings.LLM_CONTEXT_WINDOW
                    }
                },
                timeout=(
                    settings.LLM_CONNECT_TIMEOUT,
                    settings.LLM_READ_TIMEOUT
                )
            )

            response.raise_for_status()

            data = response.json()

            if not isinstance(data, dict):
                logger.warning("Invalid Ollama response.")
                return ""

            answer = data.get("response", "")

            if not isinstance(answer, str):
                logger.warning("Invalid Ollama response content.")
                return ""

            return answer.strip()

        except requests.exceptions.Timeout:

            logger.warning("Ollama inference timed out.")

        except requests.exceptions.ConnectionError:

            logger.warning("Ollama service unavailable.")

        except requests.exceptions.HTTPError as error:

            logger.error(
                "Ollama HTTP error: %s",
                error.response.status_code
                if error.response is not None
                else "Unknown"
            )

        except Exception as error:

            logger.error(
                "Ollama inference failed: %s",
                type(error).__name__
            )

        finally:

            OllamaService.inference_semaphore.release()

        return ""