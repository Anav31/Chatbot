from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Float
from sqlalchemy import DateTime

from datetime import datetime
from datetime import timedelta

from app.database.database import Base


def get_ist_time():

    return datetime.utcnow() + timedelta(
        hours=5,
        minutes=30
    )


class ChatHistory(Base):

    __tablename__ = "chat_history"

    chat_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_message = Column(
        String,
        nullable=False
    )

    bot_response = Column(
        String,
        nullable=False
    )

    response_type = Column(
        String,
        nullable=False
    )

    confidence = Column(
        Float,
        default=0.0
    )

    created_at = Column(
        DateTime,
        default=get_ist_time
    )