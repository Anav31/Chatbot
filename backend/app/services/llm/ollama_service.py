
import logging
import time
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

        start_time = time.perf_counter()

        outcome = "failed"

        try:

            response = requests.post(
                OllamaService.API_URL,
                json={
                    "model": OllamaService.MODEL_NAME,
                    "prompt": prompt,
                    "stream": False,
                    "keep_alive": settings.LLM_KEEP_ALIVE,
                    "options": {
                        "num_predict": settings.LLM_MAX_TOKENS,
                        "num_ctx": settings.LLM_CONTEXT_WINDOW,
                        "temperature": settings.LLM_TEMPERATURE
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

                outcome = "invalid_response"

                logger.warning(
                    "Invalid Ollama response."
                )

                return ""

            if data.get("done") is False:

                outcome = "incomplete_generation"

                logger.warning(
                    "Ollama generation did not complete."
                )

                return ""

            if data.get("done_reason") == "length":

                outcome = "token_limit_reached"

                logger.warning(
                    "Ollama generation reached the token limit."
                )

                return ""

            answer = data.get("response", "")

            if (
                not isinstance(answer, str)
                or not answer.strip()
            ):

                outcome = "invalid_content"

                logger.warning(
                    "Invalid or empty Ollama response content."
                )

                return ""

            outcome = "success"

            logger.info(
                "Ollama generation metrics | "
                "model=%s | "
                "prompt_tokens=%s | "
                "generated_tokens=%s | "
                "load_duration_ms=%.2f | "
                "generation_duration_ms=%.2f",
                OllamaService.MODEL_NAME,
                data.get("prompt_eval_count", 0),
                data.get("eval_count", 0),
                OllamaService.duration_to_ms(
                    data.get("load_duration", 0)
                ),
                OllamaService.duration_to_ms(
                    data.get("eval_duration", 0)
                )
            )

            return answer.strip()

        except requests.exceptions.Timeout:

            outcome = "timeout"

            logger.warning(
                "Ollama inference timed out."
            )

        except requests.exceptions.ConnectionError:

            outcome = "connection_error"

            logger.warning(
                "Ollama service unavailable."
            )

        except requests.exceptions.HTTPError as error:

            outcome = "http_error"

            logger.error(
                "Ollama HTTP error: %s",
                error.response.status_code
                if error.response is not None
                else "Unknown"
            )

        except Exception as error:

            outcome = "unexpected_error"

            logger.error(
                "Ollama inference failed: %s",
                type(error).__name__
            )

        finally:

            elapsed = (
                time.perf_counter() - start_time
            )

            OllamaService.inference_semaphore.release()

            logger.info(
                "Ollama inference completed | "
                "model=%s | "
                "outcome=%s | "
                "duration_seconds=%.3f",
                OllamaService.MODEL_NAME,
                outcome,
                elapsed
            )

        return ""

    @staticmethod
    def duration_to_ms(value):

        if (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and value >= 0
        ):

            return value / 1_000_000

        return 0.0
