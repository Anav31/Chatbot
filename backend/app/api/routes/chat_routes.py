from fastapi import APIRouter

from app.api.controllers.chat_controller import process_chat
from app.database.schemas.chat_schema import ChatRequest
from app.core.session.session_manager import session_manager


router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("/session", status_code=201)
def create_session():

    return {
        "session_id": session_manager.create_session()
    }


@router.post("/")
def chat(request: ChatRequest):

    with session_manager.acquire_session(
        request.session_id
    ):

        return process_chat(request)