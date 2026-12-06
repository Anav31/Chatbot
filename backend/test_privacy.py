
from unittest.mock import patch, MagicMock
from types import SimpleNamespace
from unittest import TestCase
from app.core.security.privacy import redact_personal_data
from app.services.chat.chat_service import ChatService
from app.services.chat.chat_history_service import ChatHistoryService
from app.services.llm.rag_service import RagService


results = []

PHONE = "9876543210"
EMAIL = "student@example.com"
NAME = "Test Student"
SESSION = "privacy-test-session"


def check(name, condition):

    results.append(bool(condition))

    print(f"[{'PASS' if condition else 'FAIL'}] {name}")


print("\n--- Personal Data Redaction ---")

check(
    "Mobile number redaction",
    redact_personal_data(PHONE) == "[PHONE_REDACTED]"
)

check(
    "International prefix redaction",
    redact_personal_data("+91 98765 43210")
    == "[PHONE_REDACTED]"
)

check(
    "Email redaction",
    redact_personal_data(EMAIL) == "[EMAIL_REDACTED]"
)

check(
    "Multiple personal identifiers",
    redact_personal_data(f"{PHONE} {EMAIL}")
    == "[PHONE_REDACTED] [EMAIL_REDACTED]"
)

check(
    "Normal query remains unchanged",
    redact_personal_data("What are the course fees?")
    == "What are the course fees?"
)


print("\n--- Chat History Protection ---")

with patch(
    "app.services.chat.chat_history_service.SessionLocal"
) as mock_session:

    db = MagicMock()
    mock_session.return_value = db

    ChatHistoryService.save_chat(
        user_message=f"My number is {PHONE}",
        bot_response=f"Email: {EMAIL}",
        response_type="rag_answer",
        confidence=0.85
    )

    record = db.add.call_args.args[0]

    check(
        "Stored user message is sanitized",
        PHONE not in record.user_message
        and "[PHONE_REDACTED]" in record.user_message
    )

    check(
        "Stored bot response is sanitized",
        EMAIL not in record.bot_response
        and "[EMAIL_REDACTED]" in record.bot_response
    )

    check(
        "Analytics metadata preserved",
        record.response_type == "rag_answer"
        and record.confidence == 0.85
    )


with patch.object(
    ChatHistoryService, "save_chat"
) as mock_history:

    ChatService.save_chat_history(
        NAME,
        {
            "response_type": "lead_collection",
            "bot_response": "Please provide your phone number."
        }
    )

    check(
        "Lead collection message protected",
        mock_history.call_args.kwargs["user_message"]
        == "[LEAD_COLLECTION_MESSAGE]"
    )
    
print("\n--- Session Data Minimization ---")

ChatService.update_session_context(
    SESSION,
    {
        "intent": "course_fees",
        "answer": "Contact the institute for details."
    },
    f"My number is {PHONE}"
)

context = ChatService.session_contexts[SESSION]

check(
    "Raw message not retained in session context",
    "last_message" not in context
    and PHONE not in str(context)
)

ChatService.lead_collection_sessions[SESSION] = {
    "state": "awaiting_course",
    "full_name": NAME,
    "phone_number": PHONE,
    "qualification": "Graduate",
    "career_goal": "Developer"
}

with patch(
    "app.services.chat.chat_service.LeadService.create_lead",
    return_value=SimpleNamespace(lead_id=1)
) as mock_lead:

    response = ChatService.process_lead_collection(
        SESSION,
        "Python"
    )

    check(
        "Original contact details preserved for lead creation",
        mock_lead.call_args.kwargs["phone_number"] == PHONE
        and mock_lead.call_args.kwargs["full_name"] == NAME
    )

    check(
        "Completed session contains no contact details",
        ChatService.completed_sessions[SESSION] == {
            "lead_id": 1
        }
    )

    check(
        "Completed lead collection session removed",
        SESSION not in ChatService.lead_collection_sessions
    )


print("\n--- LLM Prompt Protection ---")

with patch(
    "app.services.llm.rag_service.OllamaService.generate_response",
    return_value="Test response"
) as mock_llm:

    RagService.generate_answer(
        question=f"Course details? {PHONE} {EMAIL}",
        context="The institute provides professional courses "
                "and admission counseling for students."
    )

    prompt = mock_llm.call_args.args[0]

    check(
        "Personal identifiers excluded from LLM prompt",
        PHONE not in prompt
        and EMAIL not in prompt
        and "[PHONE_REDACTED]" in prompt
        and "[EMAIL_REDACTED]" in prompt
    )

print("\n--- Sensitive Logging Protection ---")

with patch.object(
    ChatHistoryService,
    "save_chat",
    side_effect=RuntimeError(
        f"Sensitive data: {PHONE} {EMAIL}"
    )
):
    with TestCase().assertLogs(
        "app.services.chat.chat_service",
        level="ERROR"
    ) as captured_logs:

        ChatService.save_chat_history(
            PHONE,
            {"response_type": "lead_collection"}
        )

log_output = "\n".join(captured_logs.output)

check(
    "Exception logs do not expose personal data",
    PHONE not in log_output
    and EMAIL not in log_output
    and "RuntimeError" in log_output
    and "Sensitive data:" not in log_output
)

# Cleanup test session data

ChatService.session_contexts.pop(SESSION, None)
ChatService.completed_sessions.pop(SESSION, None)
ChatService.lead_collection_sessions.pop(SESSION, None)


passed = sum(results)
failed = len(results) - passed

print("\n--- FINAL TEST SUMMARY ---")
print(f"Total Tests: {len(results)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")

if failed:
    raise SystemExit(1)

print("PRIVACY VALIDATION SUCCESSFUL")