from unittest.mock import patch

from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app
from app.core.config.settings import settings

from app.database.schemas.chat_schema import ChatRequest
from app.database.schemas.lead_schema import (
    LeadCreateRequest,
    InternalLeadCreateRequest,
    LeadStatusUpdateRequest
)

from app.services.chat.chat_service import ChatService
from app.services.leads.lead_service import LeadService
from app.core.session.session_manager import session_manager
results = []


def check(name, condition):

    results.append(bool(condition))

    print(
        f"[{'PASS' if condition else 'FAIL'}] {name}"
    )


def rejected(model, **data):

    try:
        model(**data)
        return False

    except ValidationError:
        return True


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
# 1. Chat Input Validation
# -----------------------------------

print("\n--- Chat Input Validation ---")

check(
    "Valid chat request accepted",
    not rejected(ChatRequest, **valid_chat)
)

for name, changes in [
    ("Empty message rejected", {"message": ""}),
    ("Whitespace message rejected", {"message": "   "}),
    ("Oversized message rejected", {"message": "a" * 2001}),
    ("Invalid message type rejected", {"message": 123}),
    ("Empty session ID rejected", {"session_id": ""}),
    ("Oversized session ID rejected", {"session_id": "a" * 44}),
    ("Invalid session characters rejected", {"session_id": "a" * 42 + "/"}),
    ("Unexpected chat field rejected", {"unexpected": True})
]:

    check(
        name,
        rejected(
            ChatRequest,
            **{**valid_chat, **changes}
        )
    )

check(
    "Message whitespace normalized",
    ChatRequest(
        session_id=session_manager.create_session(),
        message="  Hello  "
    ).message == "Hello"
)


# -----------------------------------
# 2. Lead Input Validation
# -----------------------------------

print("\n--- Lead Input Validation ---")

check(
    "Valid lead accepted",
    not rejected(LeadCreateRequest, **valid_lead)
)

for name, changes in [
    ("Empty name rejected", {"full_name": ""}),
    ("Short name rejected", {"full_name": "A"}),
    ("Oversized name rejected", {"full_name": "a" * 101}),
    ("Invalid phone rejected", {"phone_number": "1234567890"}),
    ("Short phone rejected", {"phone_number": "98765"}),
    ("Alphabetic phone rejected", {"phone_number": "abcdefghij"}),
    ("Numeric phone type rejected", {"phone_number": 9876543210}),
    ("Empty course rejected", {"course_interest": "   "}),
    ("Oversized course rejected", {"course_interest": "a" * 151}),
    ("Unexpected lead field rejected", {"unexpected": True})
]:

    check(
        name,
        rejected(
            LeadCreateRequest,
            **{**valid_lead, **changes}
        )
    )

check(
    "Oversized qualification rejected",
    rejected(
        InternalLeadCreateRequest,
        **valid_lead,
        qualification="a" * 151
    )
)

check(
    "Oversized career goal rejected",
    rejected(
        InternalLeadCreateRequest,
        **valid_lead,
        career_goal="a" * 201
    )
)

check(
    "Optional internal fields accepted",
    not rejected(
        InternalLeadCreateRequest,
        **valid_lead
    )
)


# -----------------------------------
# 3. Lead Status Validation
# -----------------------------------

print("\n--- Lead Status Validation ---")

for status in [
    "new",
    "contacted",
    "interested",
    "follow_up",
    "admitted",
    "closed"
]:

    check(
        f"Supported status accepted: {status}",
        not rejected(
            LeadStatusUpdateRequest,
            status=status
        )
    )

check(
    "Unsupported status rejected",
    rejected(
        LeadStatusUpdateRequest,
        status="invalid_status"
    )
)

check(
    "Empty status rejected",
    rejected(
        LeadStatusUpdateRequest,
        status=""
    )
)


# -----------------------------------
# 4. Conversational Validation
# -----------------------------------

print("\n--- Conversational Validation ---")

session_id = "validation-test-session"

for state, message in [
    ("awaiting_name", "A"),
    ("awaiting_phone", "1234567890"),
    ("awaiting_qualification", "a" * 151),
    ("awaiting_career_goal", "a" * 201),
    ("awaiting_course", "a" * 151)
]:

    ChatService.lead_collection_sessions[session_id] = {
        "state": state
    }

    with patch.object(LeadService, "create_lead") as mock_create:

        response = ChatService.process_lead_collection(
            session_id,
            message
        )

        check(
            f"Invalid conversational input rejected: {state}",
            response["success"] is False
            and response["response_type"] == "lead_collection"
            and ChatService.lead_collection_sessions[
                session_id
            ]["state"] == state
            and not mock_create.called
        )

ChatService.lead_collection_sessions[session_id] = {
    "state": "awaiting_name"
}

response = ChatService.process_lead_collection(
    session_id,
    "Test Student"
)

check(
    "Valid conversational input advances state",
    response["success"] is True
    and ChatService.lead_collection_sessions[
        session_id
    ]["state"] == "awaiting_phone"
)

ChatService.lead_collection_sessions.pop(
    session_id,
    None
)


# -----------------------------------
# 5. Service-Level Validation
# -----------------------------------

print("\n--- Service-Level Validation ---")

with patch(
    "app.services.leads.lead_service.SessionLocal"
) as mock_db:

    try:

        LeadService.create_lead(
            full_name="Test Student",
            phone_number="invalid",
            course_interest="AI"
        )

        invalid_rejected = False

    except ValidationError:

        invalid_rejected = True

    check(
        "Invalid lead blocked before database access",
        invalid_rejected and not mock_db.called
    )

with patch(
    "app.services.leads.lead_service.SessionLocal"
) as mock_db:

    LeadService.create_lead(
        **valid_lead,
        qualification="Graduate",
        career_goal="AI Engineer"
    )

    check(
        "Valid lead reaches database service",
        mock_db.return_value.add.called
        and mock_db.return_value.commit.called
    )


# -----------------------------------
# 6. API Input Validation
# -----------------------------------

print("\n--- API Input Validation ---")

client = TestClient(
    app,
    client=("192.0.2.10", 50000)
)

admin_headers = {
    "X-Admin-API-Key": settings.ADMIN_API_KEY
}

with patch(
    "app.api.routes.chat_routes.process_chat",
    return_value={"success": True}
) as mock_chat:

    response = client.post(
        "/chat/",
        json=valid_chat
    )

    check(
        "Valid chat API request accepted",
        response.status_code == 200
        and mock_chat.called
    )

    mock_chat.reset_mock()

    response = client.post(
        "/chat/",
        json={
            **valid_chat,
            "message": ""
        }
    )

    check(
        "Invalid chat returns 422 before inference",
        response.status_code == 422
        and not mock_chat.called
    )

with patch(
    "app.api.routes.lead_routes.create_lead",
    return_value={"success": True}
) as mock_lead:

    response = client.post(
        "/leads/",
        json=valid_lead
    )

    check(
        "Valid lead API request accepted",
        response.status_code == 200
        and mock_lead.called
    )

    mock_lead.reset_mock()

    response = client.post(
        "/leads/",
        json={
            **valid_lead,
            "phone_number": "invalid"
        }
    )

    check(
        "Invalid lead returns 422",
        response.status_code == 422
        and not mock_lead.called
    )

for lead_id in [0, -1]:

    response = client.get(
        f"/leads/{lead_id}",
        headers=admin_headers
    )

    check(
        f"Invalid lead ID rejected: {lead_id}",
        response.status_code == 422
    )

response = client.put(
    "/leads/1",
    headers=admin_headers,
    json={"status": "invalid_status"}
)

check(
    "Invalid status returns 422",
    response.status_code == 422
)


# -----------------------------------
# 7. Request Body Size Protection
# -----------------------------------

print("\n--- Request Body Size Protection ---")

size_client = TestClient(
    app,
    client=("192.0.2.20", 50000)
)

oversized_body = b"a" * (
    settings.MAX_REQUEST_SIZE + 1
)

with patch(
    "app.api.routes.chat_routes.process_chat"
) as mock_chat:

    response = size_client.post(
        "/chat/",
        content=oversized_body,
        headers={
            "Content-Type": "application/json",
            "Origin": settings.ALLOWED_ORIGINS[0]
        }
    )

    check(
        "Oversized request returns 413",
        response.status_code == 413
        and not mock_chat.called
    )

    check(
        "CORS preserved on oversized response",
        response.headers.get(
            "access-control-allow-origin"
        ) == settings.ALLOWED_ORIGINS[0]
    )

    response = size_client.post(
        "/chat/",
        content=iter([oversized_body]),
        headers={
            "Content-Type": "application/json"
        }
    )

    check(
        "Oversized streamed body rejected",
        response.status_code == 413
        and not mock_chat.called
    )


# -----------------------------------
# 8. Rate Limiting
# -----------------------------------

print("\n--- Rate Limiting ---")

rate_client = TestClient(
    app,
    client=("192.0.2.30", 50000)
)

with patch(
    "app.api.routes.chat_routes.process_chat",
    return_value={"success": True}
) as mock_chat:

    responses = [
        rate_client.post(
            "/chat/",
            json=valid_chat
        )
        for _ in range(settings.CHAT_RATE_LIMIT)
    ]

    check(
        "Chat requests within limit accepted",
        all(r.status_code == 200 for r in responses)
    )

    response = rate_client.post(
        "/chat/",
        json=valid_chat,
        headers={
            "Origin": settings.ALLOWED_ORIGINS[0]
        }
    )

    check(
        "Excessive chat request returns 429",
        response.status_code == 429
        and mock_chat.call_count == settings.CHAT_RATE_LIMIT
    )

    check(
        "Retry-After header provided",
        response.headers.get(
            "Retry-After", ""
        ).isdigit()
    )

    check(
        "CORS preserved on rate-limit response",
        response.headers.get(
            "access-control-allow-origin"
        ) == settings.ALLOWED_ORIGINS[0]
    )

    other_client = TestClient(
        app,
        client=("192.0.2.31", 50000)
    )

    response = other_client.post(
        "/chat/",
        json=valid_chat
    )

    check(
        "Independent IP remains unaffected",
        response.status_code == 200
    )

with patch(
    "app.api.routes.lead_routes.create_lead",
    return_value={"success": True}
) as mock_lead:

    responses = [
        rate_client.post(
            "/leads/",
            json=valid_lead
        )
        for _ in range(settings.LEAD_RATE_LIMIT)
    ]

    check(
        "Independent lead rate limit works",
        all(r.status_code == 200 for r in responses)
    )

    response = rate_client.post(
        "/leads/",
        json=valid_lead
    )

    check(
        "Excessive lead request returns 429",
        response.status_code == 429
        and mock_lead.call_count == settings.LEAD_RATE_LIMIT
    )


# -----------------------------------
# 9. Rate Limit Expiration
# -----------------------------------

print("\n--- Rate Limit Expiration ---")

from app.core.security.request_protection import (
    RequestProtectionMiddleware
)

limiter = RequestProtectionMiddleware(app)

key = ("test-ip", "/chat")

with patch(
    "app.core.security.request_protection.time.monotonic"
) as clock:

    start = limiter.last_cleanup

    clock.return_value = start

    limiter.check_rate_limit(key, 1)

    check(
        "Repeated request blocked within window",
        limiter.check_rate_limit(key, 1) > 0
    )

    clock.return_value = (
        start + settings.RATE_LIMIT_WINDOW + 1
    )

    check(
        "Rate limit resets after window expires",
        limiter.check_rate_limit(key, 1) == 0
    )


# -----------------------------------
# 10. Existing Security Compatibility
# -----------------------------------

print("\n--- Existing Security Compatibility ---")

response = client.get("/analytics/overview")

check(
    "Admin authentication remains enforced",
    response.status_code == 401
)

response = client.options(
    "/chat/",
    headers={
        "Origin": settings.ALLOWED_ORIGINS[0],
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "Content-Type"
    }
)

check(
    "Authorized CORS preflight remains functional",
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
    "Unauthorized CORS origin remains blocked",
    response.status_code == 400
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

    print("REQUEST SECURITY VALIDATION FAILED")
    raise SystemExit(1)

print("REQUEST SECURITY VALIDATION SUCCESSFUL")