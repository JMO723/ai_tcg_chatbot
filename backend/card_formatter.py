
import html
import re


def clean_text(text):
    text = text or ""
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text).strip()


def format_price(price):
    if isinstance(price, (int, float)):
        return f"${price:.2f}"
    return "N/A"


def format_cards(cards):

    if not cards:
        return "No matching cards found."

    # Sort printings from newest to oldest
    cards = sorted(
        cards,
        key=lambda card: (
            (card.get("set") or {}).get("release_date") or ""
        ),
        reverse=True
    )

    latest = cards[0]

    name = latest.get("name", "Unknown Card")
    attributes = latest.get("attributes") or {}
    set_info = latest.get("set") or {}
    images = latest.get("images") or []

    description = clean_text(
        attributes.get("OracleText")
        or attributes.get("Description")
        or "Description unavailable."
    )

    # Card name
    output = f"## {name}\n\n"

    # Most recent card image
    if images:
        image_url = images[0].get("medium")

        if image_url:
            output += f"![{name}]({image_url})\n\n"

    output += f"*{set_info.get('name', 'Unknown Set')}*\n\n"

    # Card description
    output += "### Card Description\n\n"
    output += f"{description}\n\n"

    # Card prices
    output += "### Prices by Printing\n\n"
    output += "| Set | Card # | Printing | Market Price |\n"
    output += "|---|---|---|---:|\n"

    for card in cards:

        set_name = (card.get("set") or {}).get(
            "name", "Unknown"
        )

        number = card.get("code") or "N/A"

        market = (
            (card.get("markets") or {}).get("tcgplayer")
            or {}
        )

        printings = market.get("printings") or [
            {
                "subTypeName": market.get("printing", "N/A"),
                "prices": market.get("prices") or {}
            }
        ]

        for printing in printings:

            variant = printing.get("subTypeName") or "N/A"

            price = (printing.get("prices") or {}).get(
                "market"
            )

            output += (
                f"| {set_name} | {number} | "
                f"{variant} | {format_price(price)} |\n"
            )

    output += "\n*Source: TCGPlayer via APITCG.*"
    output += "\n\n*Prices are subject to change.*"

    return output
