from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config.settings import settings
from app.core.logging.logging_config import configure_logging
configure_logging()
from app.api.routes.chat_routes import (
    router as chat_router
)

from app.api.routes.lead_routes import (
    router as lead_router
)

from app.api.routes.analytics_routes import (
    router as analytics_router
)
from app.core.security.request_protection import (
    RequestProtectionMiddleware
)
from fastapi.exceptions import RequestValidationError

from app.core.security.exception_handlers import (
    validation_exception_handler,
    SecureExceptionMiddleware
)
# Application initialization

app = FastAPI(
    debug=settings.DEBUG
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)

app.add_middleware(
    RequestProtectionMiddleware
)

app.add_middleware(
    SecureExceptionMiddleware
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT"],
    allow_headers=[
        "Content-Type",
        "X-Admin-API-Key"
    ],
    max_age=600
)

# Routes

app.include_router(chat_router)

app.include_router(lead_router)

app.include_router(analytics_router)