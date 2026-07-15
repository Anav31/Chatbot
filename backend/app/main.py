# To open results:
# http://127.0.0.1:8000
#
# Swagger Docs:
# http://127.0.0.1:8000/docs

from fastapi import FastAPI

from fastapi.middleware.cors import (
    CORSMiddleware
)

from app.api.routes.chat_routes import (
    router as chat_router
)

from app.api.routes.lead_routes import (
    router as lead_router
)

from app.api.routes.analytics_routes import (
    router as analytics_router
)

app = FastAPI()

# CORS

app.add_middleware(

    CORSMiddleware,

    allow_origins=[

        "http://localhost:5173",

        "http://127.0.0.1:5173"
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"]
)

# Routes

app.include_router(
    chat_router
)

app.include_router(
    lead_router
)

app.include_router(
    analytics_router
)