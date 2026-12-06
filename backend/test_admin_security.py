from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app
from app.core.config.settings import settings

client = TestClient(app, raise_server_exceptions=False)

valid_headers = {
    "X-Admin-API-Key": settings.ADMIN_API_KEY
}

invalid_headers = {
    "X-Admin-API-Key": "invalid-admin-key"
}

protected_endpoints = [
    ("GET", "/analytics/overview"),
    ("GET", "/analytics/course-stats"),
    ("GET", "/analytics/escalation-stats"),
    ("GET", "/analytics/chat-stats"),
    ("GET", "/analytics/conversion-stats"),
    ("GET", "/analytics/rag-statistics"),
    ("GET", "/analytics/recent-leads"),
    ("GET", "/leads/"),
    ("GET", "/leads/dashboard/metrics"),
    ("GET", "/leads/1"),
    ("PUT", "/leads/1")
]

results = []


def check(name, condition, actual):
    results.append(condition)
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name} | HTTP {actual}")


# Test 1: Missing and invalid credentials
print("\n--- Unauthorized Access Tests ---")

for method, endpoint in protected_endpoints:
    kwargs = {}

    if method == "PUT":
        kwargs["json"] = {"status": "contacted"}

    response = client.request(
        method, endpoint, **kwargs
    )

    check(
        f"{method} {endpoint} - Missing key",
        response.status_code == 401,
        response.status_code
    )

    response = client.request(
        method, endpoint,
        headers=invalid_headers,
        **kwargs
    )

    check(
        f"{method} {endpoint} - Invalid key",
        response.status_code == 401,
        response.status_code
    )


# Test 2: Authorized read operations
print("\n--- Authorized Access Tests ---")

for method, endpoint in protected_endpoints:
    if method != "GET":
        continue

    response = client.get(
        endpoint,
        headers=valid_headers
    )

    expected = {200}

    if endpoint == "/leads/1":
        expected.add(404)

    check(
        f"{endpoint} - Valid key",
        response.status_code in expected,
        response.status_code
    )


# Test 3: Authorized update without modifying database
print("\n--- Authorized Update Test ---")

with patch(
    "app.api.routes.lead_routes.update_lead_status",
    return_value={"message": "Test successful"}
) as mock_update:

    response = client.put(
        "/leads/1",
        headers=valid_headers,
        json={"status": "contacted"}
    )

    check(
        "Lead status update - Valid key",
        response.status_code == 200
        and mock_update.called,
        response.status_code
    )


# Test 4: Public endpoints without authentication
print("\n--- Public Endpoint Tests ---")

with patch(
    "app.api.routes.chat_routes.process_chat",
    return_value={"message": "Test successful"}
) as mock_chat:

    response = client.post(
        "/chat/",
        json={
            "session_id": "security-test-session",
            "message": "Hello"
        }
    )

    check(
        "Public chatbot",
        response.status_code == 200
        and mock_chat.called,
        response.status_code
    )


with patch(
    "app.api.routes.lead_routes.create_lead",
    return_value={"message": "Test successful"}
) as mock_lead:

    response = client.post(
        "/leads/",
        json={
            "full_name": "Security Test",
            "phone_number": "9876543210",
            "course_interest": "Python",
            "qualification": "Graduate",
            "career_goal": "Developer"
        }
    )

    check(
        "Public lead submission",
        response.status_code == 200
        and mock_lead.called,
        response.status_code
    )


# Final summary
passed = sum(results)
failed = len(results) - passed

print("\n--- FINAL TEST SUMMARY ---")
print(f"Total Tests: {len(results)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")

if failed:
    raise SystemExit(1)

print("ADMIN SECURITY VALIDATION SUCCESSFUL")