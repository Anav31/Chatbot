from app.database.database import SessionLocal

from app.database.models.chat_history_model import (
    ChatHistory
)


class ChatHistoryService:

    @staticmethod
    def save_chat(

        user_message,

        bot_response,

        response_type,

        confidence=0.0
    ):

        db = SessionLocal()

        try:

            chat = ChatHistory(

                user_message=user_message,

                bot_response=bot_response,

                response_type=response_type,

                confidence=confidence
            )

            db.add(chat)

            db.commit()

        finally:

            db.close()