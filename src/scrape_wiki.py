import requests
from bs4 import BeautifulSoup

url = "https://onepiece.fandom.com/api.php"

params = {
    "action": "parse",
    "format": "json",
}

# list of characters
characters = [
    "Nico Robin",
    "Monkey D. Dragon",
    "Sabo",
    "Arlong",
    "Nami",
    "Sanji",
    "Monkey D. Luffy"
]

# list of page terms I care about
relevant_terms = [
    "Personality",
    "Relationships",
    "Abilities",
    "Powers",
    "History"
]

# creates empty dictionary where key = character name and value = pages
character_pages = {}

# web-scrape logic
for character in characters:

    params["page"] = character
    params["prop"] = "links"

    response = requests.get(url, params=params)
    data = response.json()

    pages_to_scrape = [character]

    links = data["parse"]["links"]

    for link in links:
        page_title = link["*"]

        if page_title.startswith(character + "/"):

            is_relevant = False

            for term in relevant_terms:
                if term in page_title:
                    is_relevant = True
                    break

            # Ignore non-canon pages
            if "Non-Canon" not in page_title:

                if is_relevant and "exists" in link:
                    pages_to_scrape.append(page_title)

    # remove duplicates
    pages_to_scrape = list(dict.fromkeys(pages_to_scrape))

    character_pages[character] = pages_to_scrape


for character, pages in character_pages.items():
    print("\n" + character)

    for page in pages:
        print(" ", page)





    # for page in pages_to_scrape:

    #     params["page"] = page

    #     response = requests.get(url, params=params)
    #     data = response.json()

    #     if "parse" in data:
    #         print("Exists: " + page)
    #     else:
    #         print("Missing: " + page)


# loop through pages and extract data
# for page in pages_to_scrape:
#     params["page"] = page
#     request_page = requests.get(url, params=params)
#     page_data = request_page.json()
#     print(page_data["parse"]["title"])

# params["section"] = "2"
# response = requests.get(url, params=params)
# data = response.json()
# html = data["parse"]["text"]["*"]

# soup = BeautifulSoup(html, "html.parser")

# Gets rid of citations in text
# for citation in soup.find_all("sup", class_="reference"):
#     citation.decompose()

# bounty_terms = [
#     "bounty",
#     "bounties",
#     "wanted poster",
#     "wanted posters"
# ]

# Cleaning sentence structure
# paragraphs = soup.find_all("p")
# clean_sentences = []
# for paragraph in paragraphs:
#     text = paragraph.get_text()
#     split_txt = text.split(". ")

#     for sentence in split_txt:
#         contains_term = False

#         for term in bounty_terms:
#             if term in sentence.lower():
#                 contains_term = True
#                 break

#         if not contains_term:
#             clean_sentences.append(sentence)

#         if contains_term:
#             print("REMOVED:", sentence)











