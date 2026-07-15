from app.services.response_formatter import (
    format_kb_response,
    format_fallback_response
)


class ResponseRouter:

    def __init__(self):

        self.high_confidence = 0.60

    def route_response(self, retrieval_results):

        if not retrieval_results:

            return format_fallback_response()

        best_match = retrieval_results[0]

        confidence = best_match["score"]

        if confidence >= self.high_confidence:

            return format_kb_response(
                answer=best_match["answer"],
                intent=best_match["intent"],
                confidence=confidence
            )

        return format_fallback_response()