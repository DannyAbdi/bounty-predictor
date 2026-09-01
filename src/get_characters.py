import json
import requests

from pathlib import Path
from bs4 import BeautifulSoup


URL = "https://onepiece.fandom.com/api.php"

LIST_PAGES = [
    "List of Canon Characters/Names A-E",
    "List of Canon Characters/Names F-K",
    "List of Canon Characters/Names L-R",
    "List of Canon Characters/Names S-Z"
]

OUTPUT_PATH = Path("data/characters.json")


def get_character_names(page):

    params = {
        "action": "parse",
        "format": "json",
        "page": page,
        "prop": "text"
    }

    response = requests.get(
        URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    html = data["parse"]["text"]["*"]

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    characters = []

    for table in soup.find_all("table"):

        rows = table.find_all("tr")

        if not rows:
            continue

        # Find the header row and work out
        # which column contains character names.
        header_cells = rows[0].find_all(
            ["th", "td"]
        )

        headers = [
            cell.get_text(
                " ",
                strip=True
            )
            for cell in header_cells
        ]

        if "Name" not in headers:
            continue

        name_index = headers.index("Name")

        for row in rows[1:]:

            cells = row.find_all(
                ["th", "td"]
            )

            if len(cells) <= name_index:
                continue

            name_cell = cells[name_index]

            # Prefer the linked wiki page title because
            # this is exactly what the MediaWiki API expects.
            link = name_cell.find(
                "a"
            )

            if (
                link is not None
                and link.get("title")
            ):
                character = link[
                    "title"
                ].strip()

            else:
                character = name_cell.get_text(
                    " ",
                    strip=True
                )

            if not character:
                continue

            characters.append(
                character
            )

    return characters


def main():

    characters = []

    for page in LIST_PAGES:

        print(
            "Reading:",
            page
        )

        page_characters = (
            get_character_names(page)
        )

        print(
            "Found:",
            len(page_characters)
        )

        characters.extend(
            page_characters
        )

    # Remove duplicates while preserving
    # the order used by the wiki.
    characters = list(
        dict.fromkeys(characters)
    )

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            characters,
            f,
            ensure_ascii=False,
            indent=2
        )

    print(
        "\nTotal canon characters:",
        len(characters)
    )

    print(
        "Saved to:",
        OUTPUT_PATH
    )

    print(
        "\nFirst 20 characters:"
    )

    for character in characters[:20]:
        print(
            "-",
            character
        )


if __name__ == "__main__":
    main()