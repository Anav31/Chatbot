from fastapi import APIRouter
from app.api.controllers.chat_controller import process_chat
from app.database.schemas.chat_schema import ChatRequest

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)

@router.post("/")
def chat(request: ChatRequest):

    return process_chat(request)