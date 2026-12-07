
def format_commanders(results):

    cards = results.get("data", [])
    total = results.get("total", 0)

    if not cards:
        return "No commanders matched your search."

    output = "## Commander Search Results\n\n"

    output += (
        f"Found **{total}** matching commanders. "
        f"Showing **{len(cards)}** results.\n\n"
    )

    for index, card in enumerate(cards, start=1):

        name = card.get("name", "Unknown Card")
        mana_cost = card.get("mana_cost", "N/A")
        type_line = card.get("type_line", "N/A")

        color_identity = ", ".join(
            card.get("color_identity", [])
        ) or "Colorless"

        description = card.get("oracle_text")
        images = card.get("image_uris") or {}
        faces = card.get("card_faces") or []

        # Handle double-faced cards
        if faces:

            if not images:
                images = faces[0].get("image_uris") or {}

            if not description:
                description = "\n\n".join(
                    face.get("oracle_text", "")
                    for face in faces
                )

            if mana_cost == "N/A":
                mana_cost = faces[0].get("mana_cost", "N/A")

        image_url = images.get("normal")

        output += f"## {index}. {name}\n\n"

        if image_url:
            output += f"![{name}]({image_url})\n\n"

        output += f"**Mana Cost:** {mana_cost}\n\n"
        output += f"**Color Identity:** {color_identity}\n\n"
        output += f"**Type:** {type_line}\n\n"

        output += "### Card Description\n\n"

        output += (
            description or "Description unavailable."
        ).replace("\n", "\n\n") + "\n\n"

        scryfall_url = card.get("scryfall_uri")

        if scryfall_url:
            output += f"[View on Scryfall]({scryfall_url})\n\n"

        output += "---\n\n"

    output += "*Card information provided by Scryfall.*"

    return output
