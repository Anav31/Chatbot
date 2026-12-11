
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError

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

from app.api.routes.admin_auth_routes import (
    router as admin_auth_router
)

from app.core.security.request_protection import (
    RequestProtectionMiddleware
)

from app.core.security.exception_handlers import (
    validation_exception_handler,
    SecureExceptionMiddleware
)

from app.core.security.admin_response_security import (
    AdminResponseSecurityMiddleware
)


# ==========================================
# Application initialization
# ==========================================

app = FastAPI(
    debug=settings.DEBUG
)


# ==========================================
# Exception handling
# ==========================================

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)


# ==========================================
# Security middleware
# ==========================================

app.add_middleware(
    RequestProtectionMiddleware
)

app.add_middleware(
    SecureExceptionMiddleware
)

app.add_middleware(
    AdminResponseSecurityMiddleware
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT"],
    allow_headers=[
        "Content-Type",
        "X-Admin-API-Key",
    ],
    max_age=600,
)


# ==========================================
# Application routes
# ==========================================

app.include_router(chat_router)

app.include_router(lead_router)

app.include_router(analytics_router)

app.include_router(admin_auth_router)
