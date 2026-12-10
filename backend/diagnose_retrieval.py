import time

from app.services.chat.chat_service import ChatService
from app.services.chat.response_router import ResponseRoute
from app.services.embeddings.embedding_service import (
    EmbeddingService
)


TEST_QUERIES = [

    # General course enquiries
    "What courses are available?",
    "Which courses do you offer?",
    "List all available courses",

    # Course-specific enquiries
    "Tell me about ADCA",
    "What is PDDM?",
    "What is the duration of ADCA?",
    "What are the fees of ADCA?",
    "What are the benefits of PDDM?",

    # Admission enquiries
    "How can I apply for admission?",
    "Can I join after 12th?",

    # Complex enquiries
    "Compare ADCA and PDDM",
    "Which course is best for becoming an AI engineer?",

    # Counselor enquiry
    "I want to speak to a counselor",

    # Unrelated enquiry
    "What is the weather today?",

    # Unsupported guarantee
    "Does ADCA guarantee jobs at Google?"
]


CONTEXTUAL_TEST_GROUPS = {

    "Direct course switching": [
        "What is ADCA?",
        "What are the benefits of PDDM?",
        "What is its duration?"
    ],

    "Multi-intent course switching": [
        "What is ADCA?",
        "PDDM duration and benefits",
        "Can I join after 12th?"
    ],

    "Controlled contextual synthesis": [
        "What is PDDM?",
        "Explain its benefits",
        "How will it help my career?"
    ],

    "Comparison ambiguity": [
        "What is ADCA?",
        "Compare ADCA and PDDM",
        "Tell me more",
        "What is its duration?"
    ],

    "General information context preservation": [
        "What is ADCA?",
        "What courses are available?",
        "What is its duration?"
    ],

    "Unrelated question protection": [
        "What is ADCA?",
        "What is the cost of an iPhone?",
        "What are the benefits of exercise?"
    ],

    "Unsupported guarantee protection": [
        "What is ADCA?",
        "Does it guarantee a job at Google?"
    ]
}


def display_retrieval_results(results):

    if not results:

        print("No retrieval results found.")

        return

    for rank, result in enumerate(results, start=1):

        item = ChatService.knowledge_base[
            result["index"]
        ]

        distance = result["distance"]

        confidence = 1 / (1 + distance)

        print(f"\nRank: {rank}")

        print(
            f"Intent: "
            f"{item.get('intent', 'unknown')}"
        )

        print(f"Distance: {distance:.4f}")

        print(f"Similarity score: {confidence:.4f}")

        print(
            f"Answer preview: "
            f"{item.get('answer', '')[:250]}"
        )


def diagnose_query(query, session_id):

    print("\n" + "=" * 75)
    print(f"QUERY: {query}")
    print("=" * 75)

    active_course = ChatService.session_courses.get(
        session_id
    )

    print(
        f"Active course before routing: "
        f"{active_course or 'None'}"
    )

    routing_start = time.perf_counter()

    decision = ChatService.response_router.classify(
        message=query,
        active_course=active_course
    )

    routing_elapsed = (
        time.perf_counter() - routing_start
    )

    ChatService.apply_course_context_transition(
        session_id=session_id,
        message=query,
        decision=decision
    )

    print(f"Route: {decision.route.value}")

    print(f"Reason: {decision.reason}")

    print(
        f"Authorized courses: "
        f"{decision.courses or 'None'}"
    )

    print(
        f"Information types: "
        f"{decision.information_types or 'None'}"
    )

    print(
        f"Routing time: "
        f"{routing_elapsed * 1000:.3f} ms"
    )

    if decision.matched_item:

        item = decision.matched_item

        if decision.route == ResponseRoute.DIRECT_KB:

            ChatService.update_course_context(
                session_id,
                item
            )

        print(
            f"Matched intent: "
            f"{item.get('intent', 'unknown')}"
        )

        print(
            f"Answer preview: "
            f"{item.get('answer', '')[:250]}"
        )

    if decision.response:

        print(
            f"Router response: "
            f"{decision.response}"
        )

    if decision.route in {

        ResponseRoute.KB_COMPARISON,
        ResponseRoute.MULTI_INTENT_KB

    }:

        result = (
            ChatService.intent_retrieval.retrieve_multiple(
                courses=decision.courses,
                information_types=decision.information_types
            )
        )

        matched_items = result["matched_items"]
        missing_items = result["missing_items"]

        print("\nMATCHED KNOWLEDGE BASE ENTRIES:")

        for item in matched_items:

            print(f"- {item['intent']}")

        print(
            f"Missing information: "
            f"{missing_items or 'None'}"
        )

    if decision.context_items:

        print("\nDIRECT SYNTHESIS EVIDENCE:")

        for item in decision.context_items:

            print(
                f"- {item.get('intent', 'unknown')}"
            )

        print(
            "LLM inference: Skipped in diagnostics"
        )

    requires_embedding = (

        decision.route == ResponseRoute.SEMANTIC_RETRIEVAL

        or (

            decision.route == ResponseRoute.CONTROLLED_RAG

            and not decision.context_items
        )
    )

    if requires_embedding:

        retrieval_start = time.perf_counter()

        embedding = EmbeddingService.generate_embedding(
            query
        )

        raw_results = ChatService.faiss_service.search(
            embedding,
            top_k=3
        )

        filtered_results = (
            ChatService.filter_semantic_results(
                raw_results,
                decision
            )
        )

        retrieval_elapsed = (
            time.perf_counter() - retrieval_start
        )

        print(
            f"\nSemantic retrieval time: "
            f"{retrieval_elapsed * 1000:.3f} ms"
        )

        print(
            f"Raw results: {len(raw_results)}"
        )

        print(
            f"Accepted results: "
            f"{len(filtered_results)}"
        )

        print(
            f"Rejected results: "
            f"{len(raw_results) - len(filtered_results)}"
        )

        print("\nFILTERED RETRIEVAL RESULTS:")

        display_retrieval_results(filtered_results)

        if filtered_results:

            best_distance = filtered_results[0][
                "distance"
            ]

            print(
                f"\nBest accepted distance: "
                f"{best_distance:.4f}"
            )

            print(
                f"Meets high-confidence threshold: "
                f"{best_distance <= ChatService.HIGH_CONFIDENCE}"
            )

        if decision.route == ResponseRoute.CONTROLLED_RAG:

            print(
                "LLM inference: Skipped in diagnostics"
            )

    else:

        print("Query embedding: Not required")

    print(
        f"Active course after routing: "
        f"{ChatService.session_courses.get(session_id) or 'None'}"
    )


def clear_diagnostic_context(session_id):

    ChatService.session_courses.pop(
        session_id,
        None
    )

    ChatService.session_contexts.pop(
        session_id,
        None
    )


def main():

    print("\nCHATBOT RETRIEVAL DIAGNOSTICS")

    print(
        f"Total KB documents: "
        f"{len(ChatService.knowledge_base)}"
    )

    print(
        f"High confidence threshold: "
        f"{ChatService.HIGH_CONFIDENCE}"
    )

    print(
        f"Medium confidence threshold: "
        f"{ChatService.MEDIUM_CONFIDENCE}"
    )

    print("\nINDEPENDENT QUERY DIAGNOSTICS")

    for index, query in enumerate(TEST_QUERIES):

        session_id = f"diagnostic-single-{index}"

        try:

            diagnose_query(query, session_id)

        finally:

            clear_diagnostic_context(session_id)

    print("\nMULTI-TURN CONTEXTUAL DIAGNOSTICS")

    for index, (group, queries) in enumerate(
        CONTEXTUAL_TEST_GROUPS.items()
    ):

        session_id = f"diagnostic-group-{index}"

        print("\n" + "#" * 75)

        print(f"TEST GROUP: {group}")

        print("#" * 75)

        try:

            for query in queries:

                diagnose_query(query, session_id)

        finally:

            clear_diagnostic_context(session_id)

    print("\n" + "=" * 75)
    print("DIAGNOSTICS COMPLETED")
    print("=" * 75)


if __name__ == "__main__":

    main()