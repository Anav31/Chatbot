from pydantic import BaseModel
from datetime import datetime


class Lead(BaseModel):

    lead_id: int

    full_name: str

    phone_number: str

    course_interest: str

    created_at: datetime

    status: str = "new"