import re


EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

PHONE_PATTERN = re.compile(
    r"(?<!\d)(?:\+91[\s-]?)?[6-9](?:[\s-]?\d){9}(?!\d)"
)


def redact_personal_data(text: str) -> str:

    if not text:
        return text

    text = EMAIL_PATTERN.sub("[EMAIL_REDACTED]", text)

    text = PHONE_PATTERN.sub("[PHONE_REDACTED]", text)

    return text