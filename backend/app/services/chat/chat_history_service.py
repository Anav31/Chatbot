
from app.database.database import SessionLocal

from app.database.models.chat_history_model import (
    ChatHistory
)

from app.core.security.privacy import (
    redact_personal_data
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

                user_message=redact_personal_data(
                    user_message
                ),

                bot_response=redact_personal_data(
                    bot_response
                ),

                response_type=response_type,

                confidence=confidence
            )

            db.add(chat)

            db.commit()

        except Exception:

            db.rollback()

            raise

        finally:

            db.close()
