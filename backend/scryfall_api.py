
import requests

BASE_URL = "https://api.scryfall.com/cards/search"


def search_commanders(
    colors=None,
    oracle_text=None,
    creature_type=None,
    max_mana_value=None,
    limit=10
):

    # Only retrieve eligible, legal commanders
    query = [
        "is:commander",
        "legal:commander"
    ]

    # Exact color identity
    if colors is not None:
        query.append(f"id={colors}")

    # Search card rules text
    if oracle_text:
        query.append(f'o:"{oracle_text}"')

    # Search creature types
    if creature_type:
        query.append(f't:"{creature_type}"')

    # Maximum mana value
    if max_mana_value is not None:
        query.append(f"mv<={max_mana_value}")

    params = {
        "q": " ".join(query),
        "unique": "cards",
        "order": "edhrec"
    }

    headers = {
        "User-Agent": "AI-TCG-Assistant/1.0",
        "Accept": "application/json"
    }

    response = requests.get(
        BASE_URL,
        params=params,
        headers=headers,
        timeout=15
    )

    if response.status_code == 404:
        return {
            "data": [],
            "total": 0
        }

    response.raise_for_status()

    results = response.json()

    return {
        "data": results.get("data", [])[:limit],
        "total": results.get("total_cards", 0)
    }


if __name__ == "__main__":

    results = search_commanders(
        colors="U",
        oracle_text="artifact"
    )

    print(f"Found {results['total']} commanders.")

    for card in results["data"]:

        print("\n" + "=" * 50)

        print(f"Name: {card.get('name')}")
        print(f"Mana Cost: {card.get('mana_cost')}")
        print(f"Color Identity: {card.get('color_identity')}")
        print(f"Type: {card.get('type_line')}")
        print(f"Description: {card.get('oracle_text')}")
