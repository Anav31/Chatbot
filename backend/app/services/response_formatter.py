def format_kb_response(
    answer: str,
    intent: str,
    confidence: float
):

    return {
        "success": True,
        "response_type": "kb_answer",
        "intent": intent,
        "confidence": round(confidence, 4),
        "answer": answer,
        "source": "knowledge_base"
    }


def format_fallback_response():

    return {
        "success": False,
        "response_type": "fallback",
        "message": (
            "I'm sorry, I couldn't fully understand your query. "
            "Please rephrase your question or contact our counselor."
        ),
        "source": "fallback_system"
    }