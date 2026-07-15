import csv
from datetime import datetime

from app.services.chat.chat_service import (
    ChatService
)


TEST_QUERIES = [

    # COURSE QUERIES
    "What is PDDM + AI?",
    "Tell me about ADCA + AI.",
    "What is CBC + AI?",
    "What is CDTP + AI?",
    "What is DCA + AI?",
    "Tell me about Graphic Designing Course.",
    "What is the duration of ADCA?",
    "What is the eligibility for PDDM?",
    "What will I learn in DCA?",
    "Which AI tools are included?",

    # PLACEMENT QUERIES
    "Do you provide placements?",
    "Can I get placement after digital marketing?",
    "What jobs can I get after PDDM?",
    "Do you offer internship opportunities?",
    "Do you provide resume assistance?",
    "Can I work as a freelancer after PDDM?",
    "Do you provide career counseling?",

    # ADMISSION QUERIES
    "How can I take admission?",
    "What documents are required?",
    "Can graduates join PDDM?",
    "What is the admission process?",
    "Can working professionals join?",
    "Do you provide certificates?",
    "Are classes available online?",

    # FEES QUERIES
    "What are the fees for ADCA?",
    "What are the fees for PDDM?",
    "Do you offer EMI options?",
    "Can I pay fees in installments?",

    # INSTITUTE QUERIES
    "Tell me about DOT-NET Institute.",
    "Do you provide practical training?",
    "Do you provide live projects?",
    "Do you provide AI-enabled training?",

    # AMBIGUOUS QUERIES
    "Tell me about the course.",
    "I want a job.",
    "What should I study?",
    "Can you help me?",
    "I need guidance.",
    "Which course is right for me?",

    # OUT OF DOMAIN QUERIES
    "What is NASA?",
    "Tell me about NVIDIA.",
    "Who is Virat Kohli?",
    "What is Bitcoin?",
    "What is ChatGPT?",
    "Tell me about Porsche.",
    "What is AWS?",
    "Who is Elon Musk?",
    "Tell me about Tesla.",

    "I want admission",
    "Can someone call me?",
    "I want to talk to a counselor",
    "I need career guidance",
    "Help me choose a course",
    "I want to join DOT-NET Institute"
]


def run_test_suite():

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    output_file = (
        f"chatbot_test_results_{timestamp}.csv"
    )

    total_queries = 0

    kb_answers = 0
    clarifications = 0
    soft_fallbacks = 0
    hard_fallbacks = 0

    clarification_queries = []
    soft_fallback_queries = []
    hard_fallback_queries = []

    with open(
        output_file,
        mode="w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Query",
            "Response Type",
            "Distance",
            "Confidence",
            "Intent",
            "Bot Response"
        ])

        for query in TEST_QUERIES:

            response = (
                ChatService.process_message(
                    query
                )
            )

            total_queries += 1

            response_type = (
                response.get(
                    "response_type",
                    "unknown"
                )
            )

            if response_type == "kb_answer":

                kb_answers += 1

            elif response_type == "clarification":

                clarifications += 1

                clarification_queries.append(
                    query
                )

            elif response_type == "soft_fallback":

                soft_fallbacks += 1

                soft_fallback_queries.append(
                    query
                )

            elif response_type == "hard_fallback":

                hard_fallbacks += 1

                hard_fallback_queries.append(
                    query
                )

            writer.writerow([
                query,
                response.get(
                    "response_type"
                ),
                response.get(
                    "distance"
                ),
                response.get(
                    "confidence"
                ),
                response.get(
                    "intent",
                    ""
                ),
                response.get(
                    "bot_response"
                )
            ])

    print("\n" + "=" * 60)

    print(
        "\nCHATBOT EVALUATION SUMMARY\n"
    )

    print(
        f"Total Queries: {total_queries}"
    )

    print(
        f"KB Answers: {kb_answers}"
    )

    print(
        f"Clarifications: {clarifications}"
    )

    print(
        f"Soft Fallbacks: {soft_fallbacks}"
    )

    print(
        f"Hard Fallbacks: {hard_fallbacks}"
    )

    print(
        f"\nResults saved to:\n{output_file}"
    )

    print("\n" + "=" * 60)

    print("\nCLARIFICATION QUERIES")
    print("-" * 60)

    for query in clarification_queries:

        print(f"• {query}")

    print("\nSOFT FALLBACK QUERIES")
    print("-" * 60)

    for query in soft_fallback_queries:

        print(f"• {query}")

    print("\nHARD FALLBACK QUERIES")
    print("-" * 60)

    for query in hard_fallback_queries:

        print(f"• {query}")

    print("\n" + "=" * 60)


if __name__ == "__main__":

    run_test_suite()