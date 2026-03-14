class AnswerService:
    def format_number(self, value):
        if isinstance(value, float):
            return f"{value:,.2f}"
        if isinstance(value, int):
            return f"{value:,}"
        return str(value)

    def summarize_route(self, route_data):
        if "error" in route_data:
            return route_data["error"]

        load_factor = route_data["load_factor"]
        distance = route_data["average_distance"]
        passengers = route_data["total_passengers"]

        if load_factor >= 0.8:
            strength = "strong seat utilization"
        elif load_factor >= 0.65:
            strength = "moderate seat utilization"
        else:
            strength = "weaker seat utilization"

        if distance >= 1500:
            haul = "long-haul"
        elif distance >= 500:
            haul = "medium-haul"
        else:
            haul = "short-haul"

        response = []
        response.append("Finding")
        response.append(
            f"{route_data['route']} is a {haul} route with {strength}."
        )
        response.append("")
        response.append("Supporting Metrics")
        response.append(f"- Passengers: {self.format_number(passengers)}")
        response.append(f"- Seats: {self.format_number(route_data['total_seats'])}")
        response.append(
            f"- Departures: {self.format_number(route_data['total_departures'])}"
        )
        response.append(f"- Load factor: {route_data['load_factor']:.4f}")
        response.append(
            f"- Passengers per departure: "
            f"{self.format_number(route_data['passengers_per_departure'])}"
        )
        response.append(
            f"- Seats per departure: "
            f"{self.format_number(route_data['seats_per_departure'])}"
        )
        response.append(
            f"- Average distance: {self.format_number(distance)} miles"
        )
        response.append("")
        response.append("Interpretation")
        response.append(
            "This summary reflects demand and capacity alignment based on "
            "passenger volume, seat supply, and flight frequency."
        )
        response.append("")
        response.append("Limitations")
        response.append(
            "This does not directly measure profitability, fare yield, "
            "or operating cost."
        )

        return "\n".join(response)

    def summarize_comparison(self, comparison_data):
        if "error" in comparison_data:
            return comparison_data["error"]

        route_1 = comparison_data["route_1"]
        route_2 = comparison_data["route_2"]

        if "error" in route_1:
            return route_1["error"]
        if "error" in route_2:
            return route_2["error"]

        better_load_factor_route = (
            route_1["route"]
            if route_1["load_factor"] > route_2["load_factor"]
            else route_2["route"]
        )

        higher_volume_route = (
            route_1["route"]
            if route_1["total_passengers"] > route_2["total_passengers"]
            else route_2["route"]
        )

        response = []
        response.append("Finding")
        response.append(
            f"{better_load_factor_route} has the stronger load factor, "
            f"while {higher_volume_route} carries the higher passenger volume."
        )
        response.append("")
        response.append("Supporting Metrics")
        response.append(
            f"- {route_1['route']}: passengers={self.format_number(route_1['total_passengers'])}, "
            f"load_factor={route_1['load_factor']:.4f}, "
            f"distance={self.format_number(route_1['average_distance'])} miles"
        )
        response.append(
            f"- {route_2['route']}: passengers={self.format_number(route_2['total_passengers'])}, "
            f"load_factor={route_2['load_factor']:.4f}, "
            f"distance={self.format_number(route_2['average_distance'])} miles"
        )
        response.append("")
        response.append("Interpretation")
        response.append(
            "Higher load factor suggests better seat utilization, while "
            "higher passenger volume indicates stronger traffic demand."
        )
        response.append("")
        response.append("Limitations")
        response.append(
            "This comparison does not include fares, revenue, operating costs, "
            "or schedule competitiveness."
        )

        return "\n".join(response)

    def summarize_top_routes(self, routes_data):
        if not routes_data:
            return "No route data available."

        response = []
        response.append("Finding")
        response.append(
            "These are the highest-volume routes in the current processed dataset."
        )
        response.append("")
        response.append("Top Routes")

        for idx, route in enumerate(routes_data[:10], start=1):
            response.append(
                f"{idx}. {route['route']} | passengers={self.format_number(int(route['PASSENGERS']))} | "
                f"load_factor={route['load_factor']:.4f} | "
                f"distance={self.format_number(route['DISTANCE'])} miles"
            )

        response.append("")
        response.append("Interpretation")
        response.append(
            "These routes combine large traffic demand with substantial seat supply "
            "and are likely major commercial corridors."
        )
        response.append("")
        response.append("Limitations")
        response.append(
            "Top passenger counts do not automatically imply best profitability."
        )

        return "\n".join(response)

    def summarize_low_load_routes(self, routes_data):
        if not routes_data:
            return "No low load factor route data available."

        response = []
        response.append("Finding")
        response.append(
            "These routes show the weakest seat utilization among the filtered route set."
        )
        response.append("")
        response.append("Low Load Factor Routes")

        for idx, route in enumerate(routes_data[:10], start=1):
            response.append(
                f"{idx}. {route['route']} | passengers={self.format_number(int(route['PASSENGERS']))} | "
                f"load_factor={route['load_factor']:.4f} | "
                f"departures={self.format_number(route['DEPARTURES_PERFORMED'])}"
            )

        response.append("")
        response.append("Interpretation")
        response.append(
            "Low load factor can indicate weak demand relative to seat supply, "
            "but some routes may also reflect niche, regional, or operationally unusual patterns."
        )
        response.append("")
        response.append("Limitations")
        response.append(
            "These results are sensitive to route filtering and do not prove a route is unprofitable."
        )

        return "\n".join(response)

    def summarize_network(self, network_data):
        if "error" in network_data:
            return network_data["error"]

        response = []
        response.append("Finding")
        response.append(
            "This summary describes the overall size and traffic profile of the processed airline network."
        )
        response.append("")
        response.append("Supporting Metrics")
        response.append(
            f"- Total routes: {self.format_number(network_data['total_routes'])}"
        )
        response.append(
            f"- Total carriers: {self.format_number(network_data['total_carriers'])}"
        )
        response.append(
            f"- Total passengers: {self.format_number(network_data['total_passengers'])}"
        )
        response.append(
            f"- Total seats: {self.format_number(network_data['total_seats'])}"
        )
        response.append(
            f"- Total departures: {self.format_number(network_data['total_departures'])}"
        )
        response.append(
            f"- Average load factor: {network_data['average_load_factor']:.4f}"
        )
        response.append(
            f"- Busiest route: {network_data['busiest_route']}"
        )
        response.append(
            f"- Busiest route passengers: "
            f"{self.format_number(network_data['busiest_route_passengers'])}"
        )
        response.append(
            f"- Lowest load factor route: {network_data['lowest_load_factor_route']}"
        )
        response.append(
            f"- Lowest load factor value: "
            f"{network_data['lowest_load_factor_value']:.4f}"
        )
        response.append("")
        response.append("Interpretation")
        response.append(
            "The network summary provides a macro-level view of traffic scale, "
            "capacity, and route utilization."
        )
        response.append("")
        response.append("Limitations")
        response.append(
            "This overview does not capture fare structure, seasonality effects, "
            "or route-level profitability."
        )

        return "\n".join(response)

    def generate_response(self, router_output):
        intent = router_output.get("intent")
        result = router_output.get("result")

        if "error" in router_output:
            return router_output["error"]

        if intent == "route_summary":
            return self.summarize_route(result)

        if intent == "compare_routes":
            return self.summarize_comparison(result)

        if intent == "top_routes":
            return self.summarize_top_routes(result)

        if intent == "low_load_routes":
            return self.summarize_low_load_routes(result)

        if intent == "network_summary":
            return self.summarize_network(result)

        return (
            "I could not generate a response for this query. "
            "The intent may be unsupported."
        )