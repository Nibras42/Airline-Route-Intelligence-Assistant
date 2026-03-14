import json
from openai import OpenAI
from app.config import OPENAI_API_KEY, OPENAI_MODEL
from app.services.data_service import DataService
from app.services.answer_service import AnswerService


class LLMService:
    def __init__(self):
        if not OPENAI_API_KEY:
            raise ValueError(
                "OPENAI_API_KEY is missing. Please set it in your .env file."
            )

        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model = OPENAI_MODEL
        self.data_service = DataService()
        self.answer_service = AnswerService()

    def get_tools(self):
        return [
            {
                "type": "function",
                "name": "get_route_summary",
                "description": "Get a summary of a single airline route such as PHX-LAX.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "origin": {
                            "type": "string",
                            "description": "Three-letter origin airport code, for example PHX"
                        },
                        "dest": {
                            "type": "string",
                            "description": "Three-letter destination airport code, for example LAX"
                        }
                    },
                    "required": ["origin", "dest"],
                    "additionalProperties": False
                }
            },
            {
                "type": "function",
                "name": "compare_routes",
                "description": "Compare two airline routes such as PHX-LAX and PHX-SFO.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "route1": {
                            "type": "string",
                            "description": "Route in ORIGIN-DEST format, for example PHX-LAX"
                        },
                        "route2": {
                            "type": "string",
                            "description": "Route in ORIGIN-DEST format, for example PHX-SFO"
                        }
                    },
                    "required": ["route1", "route2"],
                    "additionalProperties": False
                }
            },
            {
                "type": "function",
                "name": "get_top_routes_by_passengers",
                "description": "Return the busiest airline routes by passenger count.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "n": {
                            "type": "integer",
                            "description": "Number of routes to return",
                            "default": 10
                        }
                    },
                    "required": [],
                    "additionalProperties": False
                }
            },
            {
                "type": "function",
                "name": "get_low_load_factor_routes",
                "description": "Return routes with the lowest load factors among filtered passenger routes.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "n": {
                            "type": "integer",
                            "description": "Number of routes to return",
                            "default": 10
                        },
                        "min_departures": {
                            "type": "integer",
                            "description": "Minimum departures threshold",
                            "default": 10
                        },
                        "min_passengers": {
                            "type": "integer",
                            "description": "Minimum passengers threshold",
                            "default": 100
                        }
                    },
                    "required": [],
                    "additionalProperties": False
                }
            },
            {
                "type": "function",
                "name": "get_network_summary",
                "description": "Return a summary of the processed airline network.",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": [],
                    "additionalProperties": False
                }
            }
        ]

    def call_tool(self, tool_name, arguments):
        if tool_name == "get_route_summary":
            return self.data_service.get_route_summary(
                arguments["origin"],
                arguments["dest"]
            )

        if tool_name == "compare_routes":
            return self.data_service.compare_routes(
                arguments["route1"],
                arguments["route2"]
            )

        if tool_name == "get_top_routes_by_passengers":
            return self.data_service.get_top_routes_by_passengers(
                arguments.get("n", 10)
            )

        if tool_name == "get_low_load_factor_routes":
            return self.data_service.get_low_load_factor_routes(
                n=arguments.get("n", 10),
                min_departures=arguments.get("min_departures", 10),
                min_passengers=arguments.get("min_passengers", 100)
            )

        if tool_name == "get_network_summary":
            return self.data_service.get_network_summary()

        return {"error": f"Unknown tool: {tool_name}"}

    def build_final_prompt(self, user_query, structured_answer):
        return f"""
You are an aviation analytics assistant.

Use only the structured analysis below.
Do not invent numbers, profitability claims, or unsupported causes.
Be concise, analytical, and professional.

User Query:
{user_query}

Structured Analysis:
{structured_answer}

Write the final answer using exactly these sections:
1. Finding
2. Key Evidence
3. Interpretation
4. Limitations
""".strip()

    def generate_response(self, user_query: str):
        first_response = self.client.responses.create(
            model=self.model,
            input=user_query,
            tools=self.get_tools(),
            tool_choice="auto"
        )

        function_calls = [
            item for item in first_response.output
            if getattr(item, "type", None) == "function_call"
        ]

        if not function_calls:
            text = getattr(first_response, "output_text", None)
            if text:
                return text.strip(), {"note": "No tool call was made by the model."}

            return (
                "The model did not return a tool call or a text response.",
                {"error": "No tool call or text response returned."}
            )

        structured_answers = []
        tool_outputs = []
        collected_tool_results = []

        for call in function_calls:
            tool_name = call.name
            arguments = json.loads(call.arguments)
            tool_result = self.call_tool(tool_name, arguments)

            collected_tool_results.append({
                "tool_name": tool_name,
                "arguments": arguments,
                "tool_result": tool_result
            })

            if tool_name == "get_route_summary":
                structured_answer = self.answer_service.summarize_route(tool_result)
            elif tool_name == "compare_routes":
                structured_answer = self.answer_service.summarize_comparison(tool_result)
            elif tool_name == "get_top_routes_by_passengers":
                structured_answer = self.answer_service.summarize_top_routes(tool_result)
            elif tool_name == "get_low_load_factor_routes":
                structured_answer = self.answer_service.summarize_low_load_routes(tool_result)
            elif tool_name == "get_network_summary":
                structured_answer = self.answer_service.summarize_network(tool_result)
            else:
                structured_answer = str(tool_result)

            structured_answers.append(structured_answer)

            tool_outputs.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": json.dumps(tool_result)
            })

        combined_structured_answer = "\n\n".join(structured_answers)

        final_prompt = self.build_final_prompt(
            user_query=user_query,
            structured_answer=combined_structured_answer
        )

        second_response = self.client.responses.create(
            model=self.model,
            previous_response_id=first_response.id,
            input=tool_outputs + [
                {
                    "role": "user",
                    "content": final_prompt
                }
            ]
        )

        return second_response.output_text.strip(), {
            "structured_answer": combined_structured_answer,
            "tool_calls": collected_tool_results
        }