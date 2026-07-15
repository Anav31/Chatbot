from pydantic import BaseModel


class LeadCreateRequest(BaseModel):

    full_name: str

    phone_number: str

    course_interest: str


class LeadStatusUpdateRequest(BaseModel):

    status: str


class LeadResponse(BaseModel):

    success: bool

    lead_id: int

    message: str