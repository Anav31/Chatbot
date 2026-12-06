from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

class LeadCreateRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        strict=True
    )

    full_name: str = Field(
        min_length=2,
        max_length=100
    )

    phone_number: str = Field(
        pattern=r"^[6-9][0-9]{9}$"
    )

    course_interest: str = Field(
        min_length=1,
        max_length=150
    )

class InternalLeadCreateRequest(LeadCreateRequest):

    qualification: str | None = Field(
        default=None,
        min_length=1,
        max_length=150
    )

    career_goal: str | None = Field(
        default=None,
        min_length=1,
        max_length=200
    )

class LeadStatusUpdateRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        strict=True
    )

    status: Literal[
        "new",
        "contacted",
        "interested",
        "follow_up",
        "admitted",
        "closed"
    ]

class LeadResponse(BaseModel):

    success: bool

    lead_id: int

    message: str