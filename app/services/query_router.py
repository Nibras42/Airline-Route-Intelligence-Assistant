import re
from app.services.data_service import DataService


class QueryRouter:
    def __init__(self):
        self.data_service = DataService()

    def extract_routes(self, query: str):
        pattern = r"\b([A-Z]{3})\s*-\s*([A-Z]{3})\b|\b([A-Z]{3})\s+TO\s+([A-Z]{3})\b"
        matches = re.findall(pattern, query.upper())

        routes = []
        for match in matches:
            if match[0] and match[1]:
                routes.append(f"{match[0]}-{match[1]}")
            elif match[2] and match[3]:
                routes.append(f"{match[2]}-{match[3]}")

        return routes

    def classify_query(self, query: str):
        query_lower = query.lower()

        if "compare" in query_lower:
            return "compare_routes"

        if any(phrase in query_lower for phrase in [
            "lowest load factor",
            "low load factor",
            "worst load factor",
            "underperforming routes",
            "inefficient routes"
        ]):
            return "low_load_routes"

        if any(phrase in query_lower for phrase in [
            "top routes",
            "busiest routes",
            "most passengers",
            "highest passengers"
        ]):
            return "top_routes"

        if any(phrase in query_lower for phrase in [
            "network summary",
            "summarize the network",
            "overall network",
            "network overview"
        ]):
            return "network_summary"

        if any(phrase in query_lower for phrase in [
            "route summary",
            "summary of",
            "tell me about route",
            "show route",
            "analyze route"
        ]):
            return "route_summary"

        routes = self.extract_routes(query)

        if len(routes) == 2:
            return "compare_routes"

        if len(routes) == 1:
            return "route_summary"

        return "unknown"

    def handle_query(self, query: str):
        intent = self.classify_query(query)
        routes = self.extract_routes(query)

        if intent == "compare_routes":
            if len(routes) < 2:
                return {
                    "intent": intent,
                    "error": (
                        "I need two routes to compare. "
                        "Example: Compare PHX-LAX and PHX-SFO"
                    )
                }

            result = self.data_service.compare_routes(routes[0], routes[1])
            return {
                "intent": intent,
                "query": query,
                "result": result
            }

        if intent == "route_summary":
            if len(routes) < 1:
                return {
                    "intent": intent,
                    "error": (
                        "I need one route. "
                        "Example: Give me a summary of PHX-LAX"
                    )
                }

            origin, dest = routes[0].split("-")
            result = self.data_service.get_route_summary(origin, dest)
            return {
                "intent": intent,
                "query": query,
                "result": result
            }

        if intent == "top_routes":
            result = self.data_service.get_top_routes_by_passengers(10)
            return {
                "intent": intent,
                "query": query,
                "result": result
            }

        if intent == "low_load_routes":
            result = self.data_service.get_low_load_factor_routes(10)
            return {
                "intent": intent,
                "query": query,
                "result": result
            }

        if intent == "network_summary":
            result = self.data_service.get_network_summary()
            return {
                "intent": intent,
                "query": query,
                "result": result
            }

        return {
            "intent": "unknown",
            "query": query,
            "error": (
                "I could not understand the query. "
                "Try things like: Compare PHX-LAX and PHX-SFO, "
                "Show busiest routes, or Summarize the network."
            )
        }