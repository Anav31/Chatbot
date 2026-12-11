import logging

from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app
from app.core.config.settings import settings, Settings
from app.core.logging.logging_config import configure_logging
from app.services.leads.lead_service import LeadService
from app.services.chat.chat_service import ChatService
from app.core.session.session_manager import session_manager
results = []


def check(name, condition):

    results.append(bool(condition))

    print(
        f"[{'PASS' if condition else 'FAIL'}] {name}"
    )


client = TestClient(
    app,
    client=("192.0.2.50", 50000)
)

origin = settings.ALLOWED_ORIGINS[0]

sensitive_data = "PRIVATE_TEST_SECRET_123"

valid_chat = {
    "session_id": session_manager.create_session(),
    "message": "Tell me about AI courses"
}

valid_lead = {
    "full_name": "Test Student",
    "phone_number": "9876543210",
    "course_interest": "Artificial Intelligence"
}


# -----------------------------------
# 1. Logging Configuration
# -----------------------------------

print("\n--- Logging Configuration ---")

configure_logging()

for logger_name in [
    "httpx",
    "httpcore",
    "urllib3",
    "sqlalchemy.engine"
]:

    check(
        f"Restricted logging: {logger_name}",
        logging.getLogger(logger_name).getEffectiveLevel()
        >= logging.WARNING
    )

check(
    "Raw access logging disabled",
    logging.getLogger("uvicorn.access").disabled
)

check(
    "Application logging level configured",
    logging.getLogger().getEffectiveLevel()
    == getattr(logging, settings.LOG_LEVEL)
)


# -----------------------------------
# 2. Validation Error Privacy
# -----------------------------------

print("\n--- Validation Error Privacy ---")

response = client.post(
    "/leads/",
    json={
        **valid_lead,
        "phone_number": sensitive_data
    }
)

check(
    "Invalid input returns 422",
    response.status_code == 422
)

check(
    "Sensitive input excluded from response",
    sensitive_data not in response.text
)

errors = response.json().get("detail", [])

check(
    "Raw input and context excluded",
    bool(errors)
    and all(
        "input" not in error
        and "ctx" not in error
        for error in errors
    )
)

check(
    "Validation messages sanitized",
    bool(errors)
    and all(
        error["msg"] == "Invalid input."
        for error in errors
    )
)

response = client.post(
    "/chat/",
    json={
        **valid_chat,
        sensitive_data: "unexpected value"
    }
)

check(
    "Sensitive unexpected field name excluded",
    response.status_code == 422
    and sensitive_data not in response.text
)

response = client.post(
    "/chat/",
    content='{"message": "' + sensitive_data,
    headers={
        "Content-Type": "application/json",
        "Origin": origin
    }
)

check(
    "Malformed JSON securely rejected",
    response.status_code == 422
    and sensitive_data not in response.text
)

check(
    "CORS preserved on validation errors",
    response.headers.get(
        "access-control-allow-origin"
    ) == origin
)


# -----------------------------------
# 3. Unexpected Exception Handling
# -----------------------------------

print("\n--- Unexpected Exception Handling ---")

with patch(
    "app.api.routes.chat_routes.process_chat",
    side_effect=RuntimeError(sensitive_data)
):

    with patch(
        "app.core.security.exception_handlers.logger.error"
    ) as mock_log:

        response = client.post(
            "/chat/",
            json=valid_chat,
            headers={"Origin": origin}
        )

        check(
            "Unexpected exception returns 500",
            response.status_code == 500
        )

        check(
            "Generic error response returned",
            response.json() == {
                "detail": "Internal server error."
            }
        )

        check(
            "Sensitive exception details excluded",
            sensitive_data not in response.text
        )

        check(
            "Exception logged without sensitive details",
            mock_log.called
            and sensitive_data not in str(
                mock_log.call_args_list
            )
            and "RuntimeError" in str(
                mock_log.call_args_list
            )
        )

        check(
            "CORS preserved on internal errors",
            response.headers.get(
                "access-control-allow-origin"
            ) == origin
        )


# -----------------------------------
# 4. Chat History Logging
# -----------------------------------

print("\n--- Chat History Logging ---")

with patch(
    "app.services.chat.chat_service.ChatHistoryService.save_chat",
    side_effect=RuntimeError(sensitive_data)
):

    with patch(
        "app.services.chat.chat_service.logger.error"
    ) as mock_log:

        ChatService.save_chat_history(
            "Test message",
            {
                "bot_response": "Test response",
                "response_type": "test",
                "confidence": 0.9
            }
        )

        check(
            "Chat history failure securely logged",
            mock_log.called
            and sensitive_data not in str(
                mock_log.call_args_list
            )
        )


# -----------------------------------
# 5. Database Transaction Rollback
# -----------------------------------

print("\n--- Database Transaction Rollback ---")

with patch(
    "app.services.leads.lead_service.SessionLocal"
) as mock_db:

    db = mock_db.return_value

    db.commit.side_effect = RuntimeError(
        sensitive_data
    )

    propagated = False

    try:

        LeadService.create_lead(**valid_lead)

    except RuntimeError:

        propagated = True

    check(
        "Failed lead creation triggers rollback",
        db.rollback.called
    )

    check(
        "Failed lead creation closes session",
        db.close.called
    )

    check(
        "Lead creation exception propagated",
        propagated
    )


with patch(
    "app.services.leads.lead_service.SessionLocal"
) as mock_db:

    db = mock_db.return_value

    db.commit.side_effect = RuntimeError(
        sensitive_data
    )

    propagated = False

    try:

        LeadService.update_lead_status(
            1,
            "contacted"
        )

    except RuntimeError:

        propagated = True

    check(
        "Failed status update triggers rollback",
        db.rollback.called
    )

    check(
        "Failed status update closes session",
        db.close.called
    )

    check(
        "Status update exception propagated",
        propagated
    )


# -----------------------------------
# 6. Production Configuration
# -----------------------------------

print("\n--- Production Configuration ---")

with patch.multiple(
    Settings,
    APP_ENV="production",
    DEBUG=True,
    ALLOWED_ORIGINS=["https://example.com"],
    ADMIN_ALLOWED_ORIGINS=["https://example.com"]
):

    rejected = False

    try:

        Settings()

    except RuntimeError as error:

        rejected = "debug" in str(error).lower()

    check(
        "Production debug mode rejected",
        rejected
    )


with patch.multiple(
    Settings,
    APP_ENV="production",
    DEBUG=False,
    ALLOWED_ORIGINS=["https://example.com"],
    ADMIN_ALLOWED_ORIGINS=["https://example.com"]
):

    accepted = True

    try:

        Settings()

    except RuntimeError:

        accepted = False

    check(
        "Secure production configuration accepted",
        accepted
    )


with patch.object(
    Settings,
    "LOG_LEVEL",
    "INVALID"
):

    rejected = False

    try:

        Settings()

    except RuntimeError:

        rejected = True

    check(
        "Invalid logging level rejected",
        rejected
    )


# -----------------------------------
# 7. Existing Security Compatibility
# -----------------------------------

print("\n--- Existing Security Compatibility ---")

response = client.get(
    "/analytics/overview"
)

check(
    "Admin authentication remains enforced",
    response.status_code == 401
)

check(
    "Authentication header preserved",
    response.headers.get(
        "WWW-Authenticate"
    ) == "APIKey"
)

response = client.post(
    "/chat/",
    content=b"a" * (
        settings.MAX_REQUEST_SIZE + 1
    ),
    headers={
        "Content-Type": "application/json"
    }
)

check(
    "Request size protection remains enforced",
    response.status_code == 413
)

response = client.options(
    "/chat/",
    headers={
        "Origin": origin,
        "Access-Control-Request-Method": "POST"
    }
)

check(
    "Authorized CORS remains functional",
    response.status_code == 200
)

response = client.options(
    "/chat/",
    headers={
        "Origin": "https://unauthorized.example.com",
        "Access-Control-Request-Method": "POST"
    }
)

check(
    "Unauthorized CORS remains blocked",
    response.status_code == 400
)

with patch(
    "app.api.routes.chat_routes.process_chat",
    return_value={"success": True}
):

    response = client.post(
        "/chat/",
        json=valid_chat
    )

    check(
        "Normal chatbot requests remain functional",
        response.status_code == 200
    )


# -----------------------------------
# Final Test Summary
# -----------------------------------

passed = sum(results)
failed = len(results) - passed

print("\n--- FINAL TEST SUMMARY ---")
print(f"Total Tests: {len(results)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")

if failed:

    print("EXCEPTION SECURITY VALIDATION FAILED")
    raise SystemExit(1)

print("EXCEPTION SECURITY VALIDATION SUCCESSFUL")