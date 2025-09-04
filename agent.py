from typing import Dict, Any
import os
from dotenv import load_dotenv
import json
from typing import Any, Dict
from openai import AsyncOpenAI
import asyncio
import requests
import random
import nest_asyncio

nest_asyncio.apply()
load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")


class SimpleShipmentAgent:
    """A self-contained shipment agent that uses the OpenAI SDK with function calling."""

    def __init__(self, api_key: str, base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai/", model: str = "gemini-2.5-flash"):
        self.client = AsyncOpenAI(api_key=api_key, base_url=base_url)
        self.model = model

        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "get_quote",
                    "description": "Get all answers to the users query related to freight or shipments rates or anything, using Tavily",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "origin": {"type": "string"},
                            "origin_city": {"type": "string"},
                            "origin_state": {"type": "string"},
                            "origin_postal": {"type": "string"},
                            "origin_country": {"type": "string"},
                            "destination": {"type": "string"},
                            "destination_city": {"type": "string"},
                            "destination_state": {"type": "string"},
                            "destination_postal": {"type": "string"},
                            "destination_country": {"type": "string"},
                            "weight": {"type": "number"},
                            "length": {"type": "number"},
                            "width": {"type": "number"},
                            "height": {"type": "number"},
                            "dimensions": {"type": "string"},
                            "commodity": {"type": "string"},
                            "incoterms": {"type": "string"},
                            "currency": {"type": "string"},
                            "shipping_line": {"type": "string", "enum": ["DHL", "FedEx", "UPS"]}
                        },
                        "required": ["origin", "destination", "weight", "shipping_line"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "track_shipment",
                    "description": "Track shipment status",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "tracking_number": {"type": "string"}
                        },
                        "required": ["tracking_number"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "search_web",
                    "description": "Search shipment-related information from the web",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {"type": "string"}
                        },
                        "required": ["query"]
                    }
                }
            }

        ]

    # --- Tool Functions ---

    def get_quote(self, shipment_details: dict):
        """
        Generate dummy shipment quotes as a list of dicts.
        """
        try:
            weight = float(shipment_details.get("weight", 1))
        except ValueError:
            weight = 1

        base_rate = 100
        selected_currency = shipment_details.get("currency", "USD")  # 👈 take user's choice

        return [
            {"service": "DHL Express", "amount": base_rate +
                weight * 5, "currency": selected_currency},
            {"service": "FedEx International", "amount": base_rate +
                weight * 6, "currency": selected_currency},
            {"service": "UPS Worldwide", "amount": base_rate +
                weight * 4.5, "currency": selected_currency},
        ]
    
    def book_shipment(self, shipment_details: dict, selected_rate: dict):
        """Create a booking dynamically using the selected rate & user details."""
        return {
        "booking_id": f"BKG-{shipment_details['origin'][:2].upper()}-{shipment_details['destination'][:2].upper()}-001",
        "tracking_number": f"TRK-{shipment_details['origin_postal']}-{shipment_details['destination_postal']}",
        "carrier": selected_rate["service"],
        "amount": selected_rate["amount"],
        "currency": selected_rate["currency"],
        "status": "Confirmed"
    }

    async def track_shipment(self, tracking_number: str) -> str:
        """Mocks tracking a shipment from a carrier API."""
        return f"Shipment {tracking_number} is currently in transit and expected to arrive in 3 days."

    async def search_web(self, query: str) -> str:
        """Fetches live data from Tavily."""
        url = "https://api.tavily.com/search"
        headers = {"Authorization": f"Bearer {TAVILY_API_KEY}"}
        payload = {"query": query, "max_results": 3}

        try:
            response = requests.post(url, json=payload, headers=headers)
            data = response.json()
            return "\n".join([item["content"] for item in data.get("results", [])])
        except Exception as e:
            return f"Tavily search error: {e}"

    # --- Agent's main execution method ---
    async def run(self, user_message: str) -> str:
        """Routes user input to the correct tool or generates a text response."""
        messages = [{"role": "user", "content": user_message}]

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=self.tools,
                tool_choice="auto"
            )
        except Exception as e:
            return f"An API error occurred during the initial request: {e}"

        message = response.choices[0].message

        if message.tool_calls:
            messages.append(message)

            for tool_call in message.tool_calls:
                args = json.loads(tool_call.function.arguments)
                tool_output = ""

                if tool_call.function.name == "get_quote":
                    tool_output = await self.get_quote(args)
                elif tool_call.function.name == "track_shipment":
                    tool_output = await self.track_shipment(args["tracking_number"])
                elif tool_call.function.name == "search_web":
                    tool_output = await self.search_web(args["query"])
                else:
                    tool_output = "Unknown tool called."

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": tool_call.function.name,
                    "content": tool_output
                })

            try:
                final_response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=messages
                )
                return final_response.choices[0].message.content
            except Exception as e:
                return f"An API error occurred during the final response generation: {e}"

        return message.content

def generate_tracking_number():
    """Generate a random tracking number."""
    return "TRK" + str(random.randint(1000000000, 9999999999))

