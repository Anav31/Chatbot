from app.database.schemas.chat_schema import (
    ChatRequest
)

from app.services.chat.chat_service import (
    ChatService
)


def process_chat(
    request: ChatRequest
):

    response = ChatService.process_message(

        session_id=request.session_id,

        message=request.message
    )

    return response