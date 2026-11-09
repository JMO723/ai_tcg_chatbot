
import os
import re
import html
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("APITCG_API_KEY")
BASE_URL = "https://api.apitcg.com/api/products"



def search_cards(name, tcg="magic", limit=5):
    headers = {
        "x-api-key": API_KEY
    }

    target_name = name.strip().casefold()
    exact_matches = []

    # Search multiple pages for the exact card
    page = 1
    max_pages = 10
    page_size = 100

    while page <= max_pages:
        params = {
            "tcg": tcg,
            "name": name,
            "type": "card",
            "limit": page_size,
            "page": page
        }

        response = requests.get(
            BASE_URL,
            headers=headers,
            params=params,
            timeout=15
        )

        response.raise_for_status()
        results = response.json()

        cards = results.get("data", [])

        for card in cards:
            card_name = card.get("name", "").strip().casefold()

            if (
                card_name == target_name
                and card.get("type") == "card"
            ):
                exact_matches.append(card)

        # Stop if all results have been checked
        if not cards or len(cards) < page_size:
            break

        page += 1

    return {
        "success": True,
        "data": exact_matches[:limit],
        "total": len(exact_matches),
        "exact_match": bool(exact_matches)
    }



def display_cards(response):
    cards = response.get("data", [])

    if not cards:
        print("No cards found.")
        return

    print(f"\nFound {response.get('total', len(cards))} results")

    for index, card in enumerate(cards, start=1):
        attributes = card.get("attributes", {})
        set_info = card.get("set") or {}
        market = card.get("markets", {}).get("tcgplayer") or {}
        prices = market.get("prices") or {}

        print("\n" + "=" * 55)
        print(f"CARD {index}: {card.get('name', 'Unknown')}")
        print("=" * 55)

        print(f"Set:       {set_info.get('name', 'N/A')}")
        print(f"Number:    {card.get('code', 'N/A')}")
        print(f"Rarity:    {attributes.get('Rarity', 'N/A')}")
        print(f"Type:      {attributes.get('SubType', 'N/A')}")
        print(f"Color:     {attributes.get('Color', 'N/A')}")
        print(f"Artist:    {attributes.get('Artist', 'N/A')}")

        print("\nCard Text:")
        print(clean_text(attributes.get("OracleText")))

        price = prices.get("market")
        price_text = f"${price:.2f}" if isinstance(price, (int, float)) else "N/A"

        print(f"\nMarket Price: {price_text}")

        print(f"TCGplayer: {market.get('url', 'N/A')}")

    print("\n" + "=" * 55)


if __name__ == "__main__":
    results = search_cards("Hearthhull")
    display_cards(results)
