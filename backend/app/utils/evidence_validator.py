import unicodedata


def normalize_with_offsets(text):

    characters = []
    offsets = []

    for index, character in enumerate(text):

        normalized = unicodedata.normalize(
            "NFKC", character
        ).casefold()

        for char in normalized:

            if char.isspace():

                if not characters or characters[-1] == " ":
                    continue

                char = " "

            characters.append(char)
            offsets.append(index)

    return "".join(characters), offsets


def validate_evidence(quote, pages, preferred_page=None):

    if not quote or len(quote.strip()) < 3:
        return None

    target, _ = normalize_with_offsets(quote)
    target = target.strip()

    if not target:
        return None

    ordered_pages = sorted(
        pages,
        key=lambda page: (
            page.get("page_number") != preferred_page
        )
    )

    for page in ordered_pages:

        source = page.get("text", "")

        normalized, offsets = normalize_with_offsets(source)

        position = normalized.find(target)

        if position == -1:
            continue

        start = offsets[position]

        end = offsets[
            position + len(target) - 1
        ] + 1

        return {
            "original_excerpt": source[start:end],
            "page_number": page.get("page_number"),
            "start_char": start,
            "end_char": end,
            "validation_status": "VERIFIED"
        }

    return None
