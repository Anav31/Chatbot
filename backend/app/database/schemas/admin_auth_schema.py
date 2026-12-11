
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    field_validator,
)


class AdminLoginRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    username: str = Field(
        min_length=3,
        max_length=64,
        pattern=r"^[A-Za-z0-9_.-]+$",
    )

    password: SecretStr = Field(
        min_length=1,
        max_length=128,
    )

    @field_validator("password")
    @classmethod
    def validate_password(
        cls,
        value: SecretStr,
    ) -> SecretStr:

        if not value.get_secret_value().strip():
            raise ValueError(
                "Password must not be blank."
            )

        return value


class AdminIdentityResponse(BaseModel):

    username: str

    role: Literal["admin"] = "admin"


class AdminLoginResponse(BaseModel):

    success: Literal[True] = True

    message: str = "Login successful."

    admin: AdminIdentityResponse


class AdminLogoutResponse(BaseModel):

    success: Literal[True] = True

    message: str = "Logout successful."
