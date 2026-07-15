from app.services.confidence_service import ConfidenceService


scores = [0.91, 0.72, 0.43]


for score in scores:

    result = ConfidenceService.evaluate(score)

    print(f"\nScore: {score}")

    print(result)