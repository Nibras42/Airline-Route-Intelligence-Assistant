from app.services.query_router import QueryRouter


def main():
    router = QueryRouter()

    test_queries = [
        "Compare PHX-LAX and PHX-SFO",
        "Give me a summary of PHX-LAX",
        "Show me the busiest routes",
        "Which routes have the lowest load factor?",
        "Summarize the network",
        "Analyze route JFK to LAX",
        "Compare ATL-JFK and LAX-SFO"
    ]

    for query in test_queries:
        print("\n" + "=" * 80)
        print(f"QUERY: {query}")
        response = router.handle_query(query)
        print(response)


if __name__ == "__main__":
    main()