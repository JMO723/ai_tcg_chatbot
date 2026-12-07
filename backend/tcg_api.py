
import os
import requests
from pathlib import Path
from dotenv import load_dotenv
from card_formatter import clean_text

# Load environment variables
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

API_KEY = os.getenv("APITCG_API_KEY")
BASE_URL = "https://api.apitcg.com/api/products"


def search_cards(name, tcg="magic", limit=None):

    headers = {
        "x-api-key": API_KEY
    }

    target_name = name.strip().casefold()
    exact_matches = []

    # Pagination settings
    page = 1
    max_pages = 10
    page_size = 100

    # Search multiple pages for exact card matches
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

        # Only include exact card-name matches
        for card in cards:

            card_name = card.get("name", "").strip().casefold()

            if (
                card_name == target_name
                and card.get("type") == "card"
            ):
                exact_matches.append(card)

        # Stop when the last page is reached
        if not cards or len(cards) < page_size:
            break

        page += 1

    # Sort printings from newest to oldest
    exact_matches.sort(
        key=lambda card: (
            (card.get("set") or {}).get("release_date") or ""
        ),
        reverse=True
    )

    return {
        "success": True,
        "data": (
            exact_matches
            if limit is None
            else exact_matches[:limit]
        ),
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

        attributes = card.get("attributes") or {}
        set_info = card.get("set") or {}

        market = (
            (card.get("markets") or {}).get("tcgplayer")
            or {}
        )

        prices = market.get("prices") or {}
        images = card.get("images") or []

        print("\n" + "=" * 55)
        print(f"CARD {index}: {card.get('name', 'Unknown')}")
        print("=" * 55)

        print(f"Set:          {set_info.get('name', 'N/A')}")
        print(f"Release Date: {set_info.get('release_date', 'N/A')}")
        print(f"Number:       {card.get('code', 'N/A')}")
        print(f"Rarity:       {attributes.get('Rarity', 'N/A')}")
        print(f"Type:         {attributes.get('SubType', 'N/A')}")
        print(f"Color:        {attributes.get('Color', 'N/A')}")
        print(f"Artist:       {attributes.get('Artist', 'N/A')}")

        # Display card description
        print("\nCard Text:")

        description = (
            attributes.get("OracleText")
            or attributes.get("Description")
            or "Description unavailable."
        )

        print(clean_text(description))

        # Display market price
        price = prices.get("market")

        price_text = (
            f"${price:.2f}"
            if isinstance(price, (int, float))
            else "N/A"
        )

        print(f"\nMarket Price: {price_text}")

        # Display printing variants
        print("\nPrinting Variants:")

        printings = market.get("printings") or []

        for printing in printings:

            variant = printing.get("subTypeName", "Unknown")
            variant_prices = printing.get("prices") or {}
            variant_price = variant_prices.get("market")

            variant_price_text = (
                f"${variant_price:.2f}"
                if isinstance(variant_price, (int, float))
                else "N/A"
            )

            print(f"  {variant}: {variant_price_text}")

        # Display card image URL
        if images:
            print(f"\nImage: {images[0].get('medium', 'N/A')}")

        print(f"TCGPlayer: {market.get('url', 'N/A')}")

    print("\n" + "=" * 55)


# Standalone API testing
if __name__ == "__main__":

    results = search_cards("Anger", tcg="magic")
    display_cards(results)
