from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        strict=True
    )

    session_id: str = Field(
        min_length=43,
        max_length=43,
        pattern=r"^[a-zA-Z0-9_-]+$"
    )

    message: str = Field(
        min_length=1,
        max_length=2000
    )