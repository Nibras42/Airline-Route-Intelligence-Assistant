from app.services.query_router import QueryRouter
from app.services.answer_service import AnswerService


def main():
    router = QueryRouter()
    answer_service = AnswerService()

    test_queries = [
        "Compare PHX-LAX and PHX-SFO",
        "Give me a summary of PHX-LAX",
        "Show me the busiest routes",
        "Which routes have the lowest load factor?",
        "Summarize the network",
        "Analyze route JFK to LAX"
    ]

    for query in test_queries:
        print("\n" + "=" * 80)
        print(f"QUERY: {query}")
        router_output = router.handle_query(query)
        final_answer = answer_service.generate_response(router_output)
        print(final_answer)


if __name__ == "__main__":
    main()