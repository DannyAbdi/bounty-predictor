import requests
import re
import nltk
from nltk.tokenize import sent_tokenize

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

# loop to store all relevant character pages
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


bounty_terms = [
    "bounty",
    "bounties"
]
comparison_terms = [
    "high",
    "higher",
    "highest",
    "low",
    "lower",
    "lowest",
    "greater",
    "less",
    "largest",
    "smallest",
    "surpassed",
    "above",
    "below",
    "equal to"
]
bounty_state_terms = [
    "first bounty",
    "new bounty",
    "former bounty",
    "current bounty",
    "bounty remains unknown",
    "bounty condition",
    "bounty increased",
    "bounty decreased",
    "bounty raised",
    "received a bounty",
    "earned a bounty",
    "gained a bounty"
]
invalid_phrases = [
        "after that",
        "as a result",
        "as such",
        "most recently",
        "shortly after",
        "from this encounter",
        "at a young age"
    ]
starters = [
        "which ",
        "who ",
        "whom ",
        "whose "
    ]
subordinate_starters = [
        "although ",
        "because ",
        "despite ",
        "unless ",
        "whereas ",
        "even when ",
        "even though "
    ]
time_starters = [
        "after ",
        "before ",
        "following ",
        "when ",
        "while ",
        "since "
    ]
dangling_endings = [
        "and",
        "but",
        "because",
        "although",
        "which",
        "who",
        "with",
        "to",
        "of"
    ]
separators = [
    r"(?<!\d),(?!\d)",
    r";",
    r":"
]


clean_sentences = []
flagged_sentences = []
params["prop"] = "text"

# checks if clauses have bounties
def has_bounty_leakage(clause, comparison_terms):
    has_bounty_term = False
    has_comparison_term = False
    has_number = False
    has_ordinal_ranking = False
    has_bounty_state_term = False

    pattern = r"\d{1,3}(,\d{3})+"
    pattern2 = r"\d{3,}"
    bounty_term_pattern = r"\bbount(?:y|ies)\b(?!\s+hunters?\b)"

    # Matches things like: "5th highest", "2nd lowest", "fourth highest", "third largest"
    ordinal_pattern = (
        r"\b(?:"
        r"\d+(?:st|nd|rd|th)|"
        r"first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth"
        r")[-\s]+"
        r"(?:highest|lowest|largest|smallest)\b"
    )

    bounty_state_pattern = (
    r"\b(?:first|second|third|fourth|fifth|new|former|current|latest|previous)\s+bount(?:y|ies)\b(?!\s+hunters?\b)"
    r"|"
    r"\bbount(?:y|ies)\s+(?:was\s+|were\s+)?(?:increased|decreased|raised|changed|updated)\b"
    r"|"
    r"\b(?:received|earned|gained|given|got)\s+(?:a\s+)?bount(?:y|ies)\b"
)

    if re.search(bounty_term_pattern, clause.lower()):
        has_bounty_term = True

    for term in comparison_terms:
        comparison_pattern = r"\b" + re.escape(term) + r"\b"

        if re.search(comparison_pattern, clause.lower()):
            has_comparison_term = True
            break

    if re.search(pattern, clause) or re.search(pattern2, clause):
        has_number = True

    if re.search(ordinal_pattern, clause.lower()):
        has_ordinal_ranking = True

    if re.search(bounty_state_pattern, clause.lower()):
        has_bounty_state_term = True

    if has_number or has_ordinal_ranking or has_comparison_term or has_bounty_state_term or has_bounty_term:
        return True
    
    return False

# cleans sentences so that bounty information is removed
def clean_sentence(sentence, bounty_terms, comparison_terms):
    separator_pattern = "|".join(separators)
    has_bounty_term = False
    safe_clauses = []

    for term in bounty_terms:
        if term in sentence.lower():
            has_bounty_term = True  
            break

    if has_bounty_term:  
        clauses = re.split(separator_pattern, sentence)

        for clause in clauses:
            if not has_bounty_leakage(clause, comparison_terms):
                safe_clauses.append(clause.strip())

        cleaned_sentence = ", ".join(safe_clauses)
        return cleaned_sentence

    return sentence    

def is_valid_sentence(cleaned_sentence):
    sentence = cleaned_sentence.strip()

    if not sentence:
        return False

    words = sentence.split()

    if len(words) < 4:
        return False

    sentence_lower = sentence.lower()

    if sentence_lower in invalid_phrases:
        return False

    for starter in starters:
        if sentence_lower.startswith(starter):
            return False

    for starter in subordinate_starters:
        if sentence_lower.startswith(starter):
            if "," not in sentence:
                return False

    for starter in time_starters:
        if sentence_lower.startswith(starter):
            if "," not in sentence:
                return False

            after_comma = sentence.split(",", 1)[1].strip()

            if len(after_comma.split()) < 3:
                return False

    last_word = words[-1].lower().strip(".,;:!?\"'")

    if last_word in dangling_endings:
        return False

    return True

# for each character page, cleans text giving us the corpus we want
for character, pages in character_pages.items():

    for page in pages:
        params["page"] = page
        request_page = requests.get(url, params=params)
        page_data = request_page.json()
        html = page_data["parse"]["text"]["*"]
        print("Parsing:", character, "|", page, "| HTML length:", len(html))
        soup = BeautifulSoup(html, "html.parser")

        # Gets rid of citations in text
        for citation in soup.find_all("sup", class_="reference"):
            citation.decompose()

        paragraphs = soup.find_all("p")

        for paragraph in paragraphs:
            text = paragraph.get_text()
            split_text = sent_tokenize(text)

            for sentence in split_text:
                sentence = sentence.strip()
                cleaned_sentence = clean_sentence(sentence, bounty_terms, comparison_terms)

                if cleaned_sentence != sentence:
                    flagged_sentences.append({
                        "character": character,
                        "page": page,
                        "original": sentence,
                        "cleaned": cleaned_sentence,
                        "is_valid": is_valid_sentence(cleaned_sentence)
                    })

                if is_valid_sentence(cleaned_sentence):
                    clean_sentences.append(cleaned_sentence)

print(flagged_sentences)




