import logging

from app.core.config.settings import settings


def configure_logging():

    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL),
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(name)s | "
            "%(message)s"
        )
    )

    logging.getLogger("httpx").setLevel(
        logging.WARNING
    )

    logging.getLogger("httpcore").setLevel(
        logging.WARNING
    )

    logging.getLogger("urllib3").setLevel(
        logging.WARNING
    )

    logging.getLogger("sqlalchemy.engine").setLevel(
        logging.WARNING
    )

    logging.getLogger("uvicorn.access").disabled = True