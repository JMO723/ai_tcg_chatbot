
import os
import json
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from tcg_api import search_cards

# Load environment variables
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "openai/gpt-oss-120b"

SYSTEM_PROMPT = """
You are a knowledgeable trading card game assistant.

You help users find and understand cards from games
such as Magic: The Gathering and Pokemon.

When users ask about specific cards, use the
search_cards tool to retrieve real card information.

Rules:
- Prefer API TCG data over your training knowledge.
- Never invent card prices, attributes, or printings.
- Distinguish exact card names from partial matches.
- If the exact card is not in the returned results,
  explain that it was not found in those results.
- Explain card abilities in clear, simple language.
- Mention the card's set, artist, and market price
  when relevant and available.
- Prices are snapshots, not guaranteed live prices.
When a user asks about a specific card:
1. Use the search_cards tool to retrieve its information.
2. Only use exact card-name matches.
3. If multiple printings exist, explain their differences
   when relevant.
Use the retrieved card data to answer questions clearly.
"""

# Define the tool Groq can call
tools = [
    {
        "type": "function",
        "function": {
            "name": "search_cards",
            "description": (
                "Search trading cards by name and game "
                "using the API TCG database."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Name of the card"
                    },
                    "tcg": {
                        "type": "string",
                        "enum": ["magic", "pokemon"],
                        "description": "Trading card game"
                    }
                },
                "required": ["name", "tcg"]
            }
        }
    }
]


def ask_ai(question):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question}
    ]

    # Ask Groq whether it needs card data
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    message = response.choices[0].message

    # If Groq requests a tool, execute it
    if message.tool_calls:
        messages.append(message.model_dump(exclude_none=True))

        for tool_call in message.tool_calls:
            if tool_call.function.name != "search_cards":
                raise ValueError("Unknown tool requested")

            arguments = json.loads(
                tool_call.function.arguments
            )

            try:
                results = search_cards(
                    name=arguments["name"],
                    tcg=arguments["tcg"]
                )

                # Only send relevant fields to Groq
                cards = []

                for card in results.get("data", []):
                    market = (
                        card.get("markets", {})
                        .get("tcgplayer") or {}
                    )

                    cards.append({
                        "name": card.get("name"),
                        "set": (card.get("set") or {}).get("name"),
                        "attributes": card.get("attributes"),
                        "market_price": (
                            market.get("prices") or {}
                        ).get("market"),
                        "url": market.get("url")
                    })

                tool_result = {
                    "cards": cards,
                    "total_matches": results.get("total", 0),
                    "returned_count": len(cards)
                }

            except Exception as error:
                tool_result = {
                    "error": str(error)
                }

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(tool_result)
            })

        # Let Groq generate its final answer
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages
        )

    return response.choices[0].message.content


if __name__ == "__main__":
    print("AI TCG Chatbot")
    print("Type 'exit' to quit.\n")

    while True:
        question = input("You: ").strip()

        if question.lower() in ["exit", "quit"]:
            break

        if not question:
            continue

        try:
            answer = ask_ai(question)
            print(f"\nAI: {answer}\n")

        except Exception as error:
            print(f"\nError: {error}\n")
