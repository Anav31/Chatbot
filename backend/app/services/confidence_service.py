class ConfidenceService:

    HIGH_CONFIDENCE = 0.80
    MEDIUM_CONFIDENCE = 0.60

    @staticmethod
    def evaluate(score: float):

        """
        Evaluates similarity score confidence.
        """

        if score >= ConfidenceService.HIGH_CONFIDENCE:

            return {
                "level": "high",
                "should_answer": True,
                "should_escalate": False
            }

        elif score >= ConfidenceService.MEDIUM_CONFIDENCE:

            return {
                "level": "medium",
                "should_answer": True,
                "should_escalate": False
            }

        else:

            return {
                "level": "low",
                "should_answer": False,
                "should_escalate": True
            }