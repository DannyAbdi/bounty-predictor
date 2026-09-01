import requests 
import re
import json

from pathlib import Path
from nltk.tokenize import sent_tokenize
from bs4 import BeautifulSoup

url = "https://onepiece.fandom.com/api.php"

params = {
    "action": "parse",
    "format": "json",
    "redirects": True,
}

# load canon character list created by get_characters.py
characters_path = Path("data/characters.json")

with open(
    characters_path,
    "r",
    encoding="utf-8"
) as f:
    characters = json.load(f)

print(
    "Loaded",
    len(characters),
    "canon characters"
)

# list of page terms I care about
relevant_terms = [
    "Personality",
    "Relationships",
    "Abilities",
    "Powers",
    "History",
    "Major Battles"
]

# creates empty dictionary where key = character name and value = pages
character_pages = {}

# loop to store all relevant character pages
for i, character in enumerate(characters, start=1):
    print(f"[{i}/{len(characters)}] Discovering pages for {character}")

    params["page"] = character
    params["prop"] = "links"

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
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

    # remove exact duplicates
    pages_to_scrape = list(dict.fromkeys(pages_to_scrape))

    # remove parent pages when a more specific child page exists
    filtered_pages = [character]

    for page in pages_to_scrape:

        # always keep the main character page
        if page == character:
            continue

        has_child_page = False

        for other_page in pages_to_scrape:

            if (
                other_page != page
                and other_page.startswith(page + "/")
            ):
                has_child_page = True
                break

        if not has_child_page:
            filtered_pages.append(page)

    pages_to_scrape = filtered_pages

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
sections_to_keep = [
    "Personality",
    "Relationships",
    "Abilities and Powers",
    "Powers and Abilities",
    "History",
    "Major Battles"
]
# High-signal concepts that could reasonably affect a bounty
HIGH_SIGNAL_RE = re.compile(
    "|".join([
        # World Government / political threat
        r"\bworld government\b",
        r"\bmarine(?:s)?\b",
        r"\bfleet admiral\b",
        r"\badmiral(?:s)?\b",
        r"\bcelestial dragon(?:s)?\b",
        r"\bworld noble(?:s)?\b",
        r"\bfive elders\b",
        r"\bcipher pol\b",
        r"\bcp0\b",
        r"\bcp9\b",
        r"\brevolutionary army\b",

        # Status / influence
        r"\bemperor(?:s)?\b",
        r"\byonko\b",
        r"\bwarlord(?:s)?\b",
        r"\bworst generation\b",
        r"\bpirate king\b",
        r"\bleader(?:ship)?\b",
        r"\bcommander\b",
        r"\bfleet\b",
        r"\balliance\b",
        r"\ballied\b",
        r"\bterritor(?:y|ies)\b",
        r"\binfluence\b",
        r"\breputation\b",
        r"\binfam(?:y|ous)\b",
        r"\bnotorious\b",
        r"\bthreat(?:s|ened|ening)?\b",
        r"\bdanger(?:ous)?\b",
        r"\bfear(?:ed|s|ing|ful)?\b",
        r"\bchaos\b",

        # Combat / feats
        r"\bdefeat(?:ed|s|ing)?\b",
        r"\boverwhelm(?:ed|s|ing)?\b",
        r"\bfight(?:s|ing)?\b",
        r"\bfought\b",
        r"\bbattle(?:s|d|ing)?\b",
        r"\battack(?:ed|s|ing)?\b",
        r"\bassault(?:ed|s|ing)?\b",
        r"\bdestroy(?:ed|s|ing)?\b",
        r"\bkill(?:ed|s|ing)?\b",
        r"\bcaptur(?:e|ed|es|ing)\b",
        r"\bescape(?:d|s|ing)?\b",
        r"\binfiltrat(?:e|ed|es|ing)\b",
        r"\binvad(?:e|ed|es|ing)\b",
        r"\bimprison(?:ed|ment|ing)?\b",
        r"\bprison\b",
        r"\bhostage(?:s)?\b",
        r"\bkidnap(?:ped|s|ping)?\b",
        r"\bbroke into\b",
        r"\bbreak(?:s|ing)? into\b",
        r"\bdeclare(?:d|s|ing)? war\b",
        r"\bburn(?:ed|t|s|ing)?\b",

        # Combat capability
        r"\bhaki\b",
        r"\bdevil fruit\b",
        r"\bgear\s*\d+(?:th)?\b",
        r"\bstrength\b",
        r"\bpower(?:s|ful)?\b",
        r"\bcombat(?:ant|ants)?\b",
        r"\bweapon(?:s)?\b",
        r"\babilit(?:y|ies)\b",

        # Strategic knowledge
        r"\bponeglyph(?:s)?\b",
        r"\bvoid century\b",
        r"\bancient weapon(?:s)?\b",
        r"\bknowledge\b",
        r"\bsecret(?:s)?\b",

        # Criminal activity
        r"\bcriminal(?:s)?\b",
        r"\bcrime(?:s)?\b",
    ]),
    re.IGNORECASE
)
PERSONALITY_SIGNAL_RE = re.compile(
    "|".join([
        r"\breckless(?:ness)?\b",
        r"\bruthless(?:ness)?\b",
        r"\bcruel(?:ty)?\b",
        r"\bviolent\b",
        r"\bfearless\b",
        r"\bambitious\b",
        r"\bintelligen(?:t|ce)\b",
        r"\bstrateg(?:y|ic|ist)\b",
        r"\bcharisma(?:tic)?\b",
        r"\bleadership\b",
        r"\bauthority\b",
        r"\bdetermination\b",
        r"\bwillpower\b",
    ]),
    re.IGNORECASE
)
noise_selectors = [
        "sup.reference",
        ".references",
        ".reflist",
        "figure",
        "figcaption",
        ".caption",
        ".thumb",
        ".thumbcaption",
        ".gallery",
        ".wikia-gallery-item",
        ".portable-infobox",
        "aside",
        "nav",
        "table",
        ".mw-editsection",
        ".toc",
        "script",
        "style",
        "noscript",
        '[class*="quick-answer"]'
    ]

flagged_sentences = []
params["prop"] = "text"

def normalise_text(text):
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text)

    return text.strip()

def remove_noise(soup):
    for selector in noise_selectors:
        for element in soup.select(selector):
            element.decompose()

def mentions_character(sentence, character):
    names = {character.lower()}
    short_name = character.split()[-1].lower()
    names.add(short_name)
    sentence_lower = sentence.lower()

    for name in names:
        pattern = r"\b" + re.escape(name) + r"\b"

        if re.search(pattern, sentence_lower):
            return True
        
    return False

def should_keep_sentence(sentence, page, section_name, character):
    source = f"{page} {section_name}".lower()

    if section_name.lower() == "introduction":
        return True

    if ("abilities" in source or "powers" in source or "major battles" in source):
        return True

    if "personality" in source and "relationship" in source:
        return HIGH_SIGNAL_RE.search(sentence) is not None or PERSONALITY_SIGNAL_RE.search(sentence) is not None

    if "relationship" in source:
        character_mentioned = mentions_character(sentence, character)
        high_signal = HIGH_SIGNAL_RE.search(sentence) is not None
        return character_mentioned and high_signal

    if "history" in source:
        return HIGH_SIGNAL_RE.search(sentence) is not None

    if "personality" in source:
        return True

    return True

def deduplicate_sentences(sentences):
    seen = set()
    unique_sentences = []

    for sentence in sentences:
        sentence = normalise_text(sentence)
        key = sentence.casefold()

        if key not in seen:
            seen.add(key)
            unique_sentences.append(sentence)

    return unique_sentences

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

# checks if a sentence is in the correct format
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

# returns list of sections to scrape
def get_sections(page, character):
    if page != character:
        if "/" in page:
            page_type = page.split("/", 1)[1]
        else:
            page_type = page

        return [{
            "id": None,
            "name": page_type
        }]

    request_params = params.copy()
    request_params["page"] = page
    request_params["prop"] = "tocdata"
    request_page = requests.get(url, params=request_params, timeout=30)

    request_page.raise_for_status()
    page_data = request_page.json()

    sections = page_data["parse"]["tocdata"]["sections"]

    # Always keep the main-page introduction
    selected_sections = [{
        "id": "0",
        "name": "Introduction"
    }]

    for section in sections:

        if section.get("tocLevel") != 1:
            continue

        section_name = BeautifulSoup(
            section.get("line", ""),
            "html.parser"
        ).get_text(" ", strip=True)

        for term in sections_to_keep:

            if term.lower() in section_name.lower():

                section_id = section.get("index")

                if section_id:

                    selected_sections.append({
                        "id": section_id,
                        "name": section_name
                    })

                break

    return selected_sections

clean_corpus = {
    character: []
    for character in characters
}

for character, pages in character_pages.items():

    for page in pages:

        sections = get_sections(
            page,
            character
        )

        for section_info in sections:

            section_id = section_info["id"]
            section_name = section_info["name"]

            request_params = params.copy()

            request_params["page"] = page
            request_params["prop"] = "text"

            if section_id is not None:
                request_params["section"] = section_id

            request_page = requests.get(
                url,
                params=request_params,
                timeout=30
            )

            request_page.raise_for_status()

            page_data = request_page.json()

            html = page_data["parse"]["text"]["*"]

            print(
                "Parsing:",
                character,
                "| Page:",
                page,
                "| Section:",
                section_name
            )

            soup = BeautifulSoup(
                html,
                "html.parser"
            )

            # Remove references, captions, galleries,
            # infoboxes and other wiki noise
            remove_noise(soup)

            paragraphs = soup.find_all("p")

            for paragraph in paragraphs:

                text = paragraph.get_text(
                    " ",
                    strip=True
                )

                text = normalise_text(text)

                if not text:
                    continue

                split_text = sent_tokenize(text)

                for sentence in split_text:

                    sentence = normalise_text(sentence)

                    if not sentence:
                        continue

                    cleaned_sentence = clean_sentence(
                        sentence,
                        bounty_terms,
                        comparison_terms
                    )

                    cleaned_sentence = normalise_text(
                        cleaned_sentence
                    )

                    is_valid = is_valid_sentence(
                        cleaned_sentence
                    )

                    if cleaned_sentence != sentence:

                        flagged_sentences.append({
                            "character": character,
                            "page": page,
                            "section_id": section_id,
                            "section_name": section_name,
                            "original": sentence,
                            "cleaned": cleaned_sentence,
                            "is_valid": is_valid
                        })

                    if not is_valid:
                        continue

                    is_relevant = should_keep_sentence(
                        cleaned_sentence,
                        page,
                        section_name,
                        character
                    )

                    if is_relevant:

                        clean_corpus[character].append(
                            cleaned_sentence
                        )

# Remove duplicate sentences only after scraping is complete
for character in clean_corpus:

    clean_corpus[character] = deduplicate_sentences(
        clean_corpus[character]
    )

output_path = Path("data/character_corpus.json")
output_path.parent.mkdir(parents=True, exist_ok=True)

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(
        clean_corpus,
        f,
        ensure_ascii=False,
        indent=2
    )

print("Saved corpus to:", output_path)

# Lightweight sanity check
print("\nFinal corpus sizes:")

for character, sentences in clean_corpus.items():

    print(
        character,
        ":",
        len(sentences),
        "sentences"
    )