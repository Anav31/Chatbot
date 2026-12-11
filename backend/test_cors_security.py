from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app
from app.core.config.settings import Settings, settings


client = TestClient(app)
results = []

ALLOWED_ORIGIN = settings.ALLOWED_ORIGINS[0]
UNAUTHORIZED_ORIGIN = "https://unauthorized.example.com"


def check(name, condition):
    results.append(bool(condition))
    print(f"[{'PASS' if condition else 'FAIL'}] {name}")


def preflight(origin, method, headers="Content-Type"):
    return client.options(
        "/chat/",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": method,
            "Access-Control-Request-Headers": headers
        }
    )


print("\n--- Origin Validation ---")

for origin in settings.ALLOWED_ORIGINS:
    response = preflight(origin, "POST")

    check(
        f"Allowed origin: {origin}",
        response.status_code == 200
        and response.headers.get(
            "access-control-allow-origin"
        ) == origin
    )

response = preflight(UNAUTHORIZED_ORIGIN, "POST")

check(
    "Unauthorized origin rejected",
    response.status_code == 400
    and "access-control-allow-origin" not in response.headers
)


print("\n--- HTTP Method Restrictions ---")

for method in ["GET", "POST", "PUT"]:
    response = preflight(ALLOWED_ORIGIN, method)

    check(
        f"{method} method permitted",
        response.status_code == 200
    )

for method in ["DELETE", "PATCH"]:
    response = preflight(ALLOWED_ORIGIN, method)

    check(
        f"{method} method rejected",
        response.status_code == 400
    )


print("\n--- Request Header Restrictions ---")

response = preflight(
    ALLOWED_ORIGIN,
    "POST",
    "Content-Type"
)

check(
    "Content-Type header permitted",
    response.status_code == 200
)

response = preflight(
    ALLOWED_ORIGIN,
    "GET",
    "X-Admin-API-Key"
)

check(
    "Admin authentication header permitted",
    response.status_code == 200
)

response = preflight(
    ALLOWED_ORIGIN,
    "POST",
    "X-Unauthorized-Header"
)

check(
    "Unauthorized header rejected",
    response.status_code == 400
)


print("\n--- Credential and Cache Configuration ---")

response = preflight(ALLOWED_ORIGIN, "POST")

check(
    "Credentialed CORS enabled",
    response.headers.get(
        "access-control-allow-credentials"
    ) == "true"
)

check(
    "Preflight cache configured",
    response.headers.get("access-control-max-age") == "600"
)


print("\n--- Settings Validation ---")


def configuration_rejected(**overrides):

    if (
        "ALLOWED_ORIGINS" in overrides
        and "ADMIN_ALLOWED_ORIGINS" not in overrides
    ):

        overrides["ADMIN_ALLOWED_ORIGINS"] = (
            overrides["ALLOWED_ORIGINS"].copy()
        )

    with patch.multiple(Settings, **overrides):
        try:
            Settings()
            return False
        except (RuntimeError, ValueError):
            return True


check(
    "Wildcard origin rejected",
    configuration_rejected(ALLOWED_ORIGINS=["*"])
)

check(
    "Empty origins rejected",
    configuration_rejected(ALLOWED_ORIGINS=[])
)

check(
    "Invalid origin rejected",
    configuration_rejected(
        ALLOWED_ORIGINS=["invalid-origin"]
    )
)

check(
    "Origin containing path rejected",
    configuration_rejected(
        ALLOWED_ORIGINS=["https://example.com/chat"]
    )
)

check(
    "Production HTTP origin rejected",
    configuration_rejected(
        APP_ENV="production",
        ALLOWED_ORIGINS=["http://example.com"]
    )
)

with patch.multiple(
    Settings,
    APP_ENV="production",
    DEBUG=False,
    ALLOWED_ORIGINS=["https://example.com"],
    ADMIN_ALLOWED_ORIGINS=["https://example.com"]
):
    try:
        Settings()
        valid_https = True
    except (RuntimeError, ValueError):
        valid_https = False

check(
    "Production HTTPS origin accepted",
    valid_https
)

check(
    "Empty administrator origins rejected",
    configuration_rejected(
        ADMIN_ALLOWED_ORIGINS=[]
    )
)

check(
    "Administrator origins outside public origins rejected",
    configuration_rejected(
        ALLOWED_ORIGINS=["https://example.com"],
        ADMIN_ALLOWED_ORIGINS=[
            "https://unauthorized.example.com"
        ]
    )
)

check(
    "Missing admin API key rejected",
    configuration_rejected(ADMIN_API_KEY="")
)

check(
    "Weak admin API key rejected",
    configuration_rejected(ADMIN_API_KEY="weak-key")
)


print("\n--- Actual API Response Protection ---")

response = client.get(
    "/analytics/overview",
    headers={"Origin": ALLOWED_ORIGIN}
)

check(
    "Admin authentication remains enforced",
    response.status_code == 401
)

check(
    "Allowed origin receives CORS response header",
    response.headers.get(
        "access-control-allow-origin"
    ) == ALLOWED_ORIGIN
)

response = client.get(
    "/analytics/overview",
    headers={"Origin": UNAUTHORIZED_ORIGIN}
)

check(
    "Unauthorized origin receives no CORS permission",
    "access-control-allow-origin" not in response.headers
)


passed = sum(results)
failed = len(results) - passed

print("\n--- FINAL TEST SUMMARY ---")
print(f"Total Tests: {len(results)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")

if failed:
    raise SystemExit(1)

print("CORS SECURITY VALIDATION SUCCESSFUL")