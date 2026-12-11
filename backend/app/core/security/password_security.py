
from argon2 import PasswordHasher, Type
from argon2.exceptions import (
    InvalidHashError,
    VerificationError,
    VerifyMismatchError,
)


class PasswordSecurity:

    MIN_PASSWORD_LENGTH = 15
    MAX_PASSWORD_LENGTH = 128

    _hasher = PasswordHasher(
        time_cost=3,
        memory_cost=65536,
        parallelism=2,
        hash_len=32,
        salt_len=16,
        type=Type.ID,
    )

    @classmethod
    def hash_password(cls, password: str) -> str:

        if not isinstance(password, str):
            raise ValueError("Invalid password type.")

        if not (
            cls.MIN_PASSWORD_LENGTH
            <= len(password)
            <= cls.MAX_PASSWORD_LENGTH
        ):
            raise ValueError(
                "Password must contain between "
                "15 and 128 characters."
            )

        return cls._hasher.hash(password)

    @classmethod
    def verify_password(
        cls,
        password: str,
        password_hash: str,
    ) -> bool:

        if (
            not isinstance(password, str)
            or not isinstance(password_hash, str)
            or not password
            or len(password) > cls.MAX_PASSWORD_LENGTH
            or not password_hash.startswith("$argon2id$")
        ):
            return False

        try:

            return cls._hasher.verify(
                password_hash,
                password,
            )

        except (
            VerifyMismatchError,
            VerificationError,
            InvalidHashError,
        ):

            return False
