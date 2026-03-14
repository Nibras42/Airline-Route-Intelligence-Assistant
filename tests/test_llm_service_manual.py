from app.services.llm_service import LLMService


def main():
    llm_service = LLMService()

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
        final_answer = llm_service.generate_response(query)
        print(final_answer)


if __name__ == "__main__":
    main()