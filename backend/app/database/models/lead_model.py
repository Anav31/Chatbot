from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import DateTime

from datetime import datetime
from datetime import timedelta

from app.database.database import Base


def get_ist_time():

    return datetime.utcnow() + timedelta(
        hours=5,
        minutes=30
    )


class Lead(Base):

    __tablename__ = "leads"

    lead_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    full_name = Column(
        String,
        nullable=False
    )

    phone_number = Column(
        String,
        nullable=False
    )

    course_interest = Column(
        String,
        nullable=False
    )

    qualification = Column(
    String,
    nullable=True
    )

    career_goal = Column(
        String,
        nullable=True
    )    

    created_at = Column(
        DateTime,
        default=get_ist_time
    )

    status = Column(
        String,
        default="new"
    )