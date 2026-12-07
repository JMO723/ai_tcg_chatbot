
import os
import json
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

from tcg_api import search_cards
from card_formatter import format_cards
from scryfall_api import search_commanders
from commander_formatter import format_commanders


# Load environment variables
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "openai/gpt-oss-120b"


# System instructions
SYSTEM_PROMPT = """
You are a knowledgeable trading card game assistant.

You help users find and understand cards from games
such as Magic: The Gathering and Pokemon.

General Rules:
- Prefer retrieved API data over your training knowledge.
- Never invent card prices, attributes, or printings.
- Distinguish exact card names from partial matches.
- Explain card abilities in clear, simple language.
- Prices are snapshots, not guaranteed live prices.

Card Lookup:

When a user asks about a specific card:
1. Use the search_cards tool to retrieve its information.
2. Only use exact card-name matches.
3. If the exact card is not found, explain that it
   was not found in the returned results.
4. Mention the card's set, artist, and market price
   when relevant and available.
5. If multiple printings exist, explain their
   differences when relevant.

Commander Discovery:

When users want to discover commanders based on
colors, abilities, creature types, or mana value,
use the search_commanders tool.

Use exact Commander color identity, not casting cost.

Color codes:
White = W
Blue = U
Black = B
Red = R
Green = G
Colorless = C

Two-color combinations:
Azorius = WU
Dimir = UB
Rakdos = BR
Gruul = RG
Selesnya = GW
Orzhov = WB
Izzet = UR
Golgari = BG
Boros = RW
Simic = GU

Three-color combinations:
Bant = GWU
Esper = WUB
Grixis = UBR
Jund = BRG
Naya = RGW
Abzan = WBG
Jeskai = URW
Sultai = BGU
Mardu = RWB
Temur = GUR

Five-color identity = WUBRG

When a user asks for commanders that mention a
particular mechanic or card type, use the oracle_text
parameter.

When a user specifies a creature type, use the
creature_type parameter.

When a user specifies a maximum mana value, use
the max_mana_value parameter.

When a user specifies fewer than a certain number
of mana, adjust the maximum accordingly.

When a user requests a specific number of results,
use the limit parameter.

Do not add search filters that the user did not request.

Use search_cards for specific named card lookups.
Use search_commanders for commander discovery.
"""


# Define available AI tools
tools = [
    {
        "type": "function",
        "function": {
            "name": "search_cards",
            "description": (
                "Search trading cards by exact name and game "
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
    },
    {
        "type": "function",
        "function": {
            "name": "search_commanders",
            "description": (
                "Discover legal Magic: The Gathering "
                "commanders based on color identity, "
                "rules text, creature type, and mana value."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "colors": {
                        "type": "string",
                        "description": (
                            "Exact Commander color identity. "
                            "Examples: U, RW, RG, WUB, C."
                        )
                    },
                    "oracle_text": {
                        "type": "string",
                        "description": (
                            "Word or phrase appearing in "
                            "the card's rules text."
                        )
                    },
                    "creature_type": {
                        "type": "string",
                        "description": (
                            "Creature type such as Dinosaur, "
                            "Dragon, Zombie, or Wizard."
                        )
                    },
                    "max_mana_value": {
                        "type": "number",
                        "description": (
                            "Maximum inclusive mana value."
                        )
                    },
                    "limit": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 50,
                        "description": (
                            "Number of commanders to return. "
                            "Defaults to 10."
                        )
                    }
                }
            }
        }
    }
]


# Main AI agent
def ask_ai(question):

    formatted_results = []

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": question
        }
    ]

    # Ask Groq which tool should be used
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    message = response.choices[0].message

    # Execute requested tools
    if message.tool_calls:

        messages.append(
            message.model_dump(exclude_none=True)
        )

        for tool_call in message.tool_calls:

            tool_name = tool_call.function.name

            try:

                arguments = json.loads(
                    tool_call.function.arguments
                )

                # Commander discovery
                if tool_name == "search_commanders":

                    results = search_commanders(
                        **arguments
                    )

                    formatted_results.append(
                        format_commanders(results)
                    )

                    tool_result = {
                        "success": True,
                        "total_matches": results.get("total", 0),
                        "returned_count": len(
                            results.get("data", [])
                        )
                    }

                # Exact card lookup
                elif tool_name == "search_cards":

                    results = search_cards(
                        name=arguments["name"],
                        tcg=arguments["tcg"]
                    )

                    cards = results.get("data", [])

                    formatted_results.append(
                        format_cards(cards)
                    )

                    tool_result = {
                        "success": True,
                        "total_matches": results.get("total", 0),
                        "returned_count": len(cards)
                    }

                # Unknown tool
                else:

                    raise ValueError(
                        f"Unknown tool requested: {tool_name}"
                    )

            # Handle API or tool errors
            except Exception as error:

                print(f"{tool_name} error: {error}")

                tool_result = {
                    "success": False,
                    "error": "Unable to retrieve information."
                }

                formatted_results.append(
                    f"Unable to complete the {tool_name} "
                    "request. Please try again."
                )

            # Record tool response
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(tool_result)
            })

        # Return formatted card and commander results
        if formatted_results:

            return "\n\n---\n\n".join(
                formatted_results
            )

        # Fallback AI response
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages
        )

    # Return normal conversational response
    return (
        response.choices[0].message.content
        or "No response was generated."
    )


# Standalone terminal testing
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
