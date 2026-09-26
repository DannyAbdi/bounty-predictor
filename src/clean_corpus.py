import json
import re
import csv

from pathlib import Path

input_path = Path("data/character_corpus.json")
output_path = Path("data/character_corpus_cleaned.json")
audit_path = Path("data/audit/final_cleaning_log.csv")

with open(input_path, "r", encoding="utf-8") as f:
    corpus = json.load(f)


# -----------------------------
# Leakage patterns
# -----------------------------

amount = (
    r"(?:"
    r"\d+(?:\.\d+)?\s*(?:million|billion)"
    r"|\d{1,3}(?:[,\s]\d{3})+"
    r"|\d{3,}"
    r")\b"
)

# Implicit bounty changes:
# "it was raised to 320,000,000"
# "it has increased to 350,000,000"

implicit_bounty_pattern = re.compile(
    r"\bit\s+"
    r"(?:was|were|has|had|is)\s+"
    r"(?:been\s+)?"
    r"(?:raised|increased|reduced|lowered|"
    r"decreased|risen|changed|updated)"
    r"\s+to\s+" + amount,
    re.IGNORECASE
)

# Monetary comparisons:
# "worth over 100 million"
# "worth a mere 26 million"
# "at over 5 billion"

monetary_comparison_pattern = re.compile(
    r"\b(?:"
    r"worth\s+"
    r"(?:(?:over|under|more than|less than|"
    r"a mere|approximately|around|at least)\s+)?"
    r"|valued at\s+"
    r"|at over\s+"
    r")" + amount,
    re.IGNORECASE
)

# Explicit bounty references, excluding bounty hunters

explicit_bounty_pattern = re.compile(
    r"\bbount(?:y|ies)\b"
    r"(?![\s-]+hunters?\b)",
    re.IGNORECASE
)

# Wanted poster updates

poster_pattern = re.compile(
    r"\b(?:new|latest|updated)\s+wanted poster",
    re.IGNORECASE
)


# -----------------------------
# Sentence cleaning
# -----------------------------

def clean_sentence(sentence):

    if implicit_bounty_pattern.search(sentence):
        return None, "Implicit bounty change"

    for match in monetary_comparison_pattern.finditer(sentence):

        remaining_text = sentence[match.end():]

        # Preserve non-bounty comparisons
        if re.match(
            r"\s+(?:men\b|in the market\b)",
            remaining_text,
            re.IGNORECASE
        ):
            continue

        return None, "Monetary comparison"

    if explicit_bounty_pattern.search(sentence):
        return None, "Explicit bounty reference"

    # Preserve Usopp's achievements
    if (
        "wanted poster being upgraded" in sentence.lower()
        and "knocking out sugar" in sentence.lower()
        and "freeing all the toy slaves" in sentence.lower()
    ):
        return (
            "Usopp played a role in knocking out Sugar "
            "and freeing the toy slaves, ultimately exposing "
            "Doflamingo's years of deception.",
            "Removed wanted poster update"
        )

    # Preserve emperor status without poster update
    cleaned = re.sub(
        r"\bnew wanted poster and (?=emperor status)",
        "",
        sentence,
        flags=re.IGNORECASE
    )

    # Remove indications of recent poster updates
    cleaned = poster_pattern.sub(
        "wanted poster",
        cleaned
    )

    if cleaned != sentence:
        return cleaned, "Removed wanted poster update"

    return sentence, None


# -----------------------------
# Clean entire corpus
# -----------------------------

cleaned_corpus = {}
cleaning_log = []

removed_count = 0
modified_count = 0

for character, sentences in corpus.items():

    cleaned_sentences = []

    for sentence in sentences:

        cleaned, reason = clean_sentence(sentence)

        if cleaned is None:

            removed_count += 1

        else:

            cleaned_sentences.append(cleaned)

            if cleaned != sentence:
                modified_count += 1

        if reason is not None:

            cleaning_log.append({
                "character": character,
                "original_sentence": sentence,
                "cleaned_sentence": cleaned,
                "reason": reason
            })

    # Remove duplicates introduced during cleaning
    cleaned_corpus[character] = list(
        dict.fromkeys(cleaned_sentences)
    )


# -----------------------------
# Save cleaned corpus
# -----------------------------

with open(output_path, "w", encoding="utf-8") as f:

    json.dump(
        cleaned_corpus,
        f,
        ensure_ascii=False,
        indent=2
    )


# -----------------------------
# Save cleaning audit
# -----------------------------

audit_path.parent.mkdir(
    parents=True,
    exist_ok=True
)

with open(
    audit_path,
    "w",
    encoding="utf-8",
    newline=""
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=[
            "character",
            "original_sentence",
            "cleaned_sentence",
            "reason"
        ]
    )

    writer.writeheader()
    writer.writerows(cleaning_log)


# -----------------------------
# Summary
# -----------------------------

original_total = sum(
    len(sentences)
    for sentences in corpus.values()
)

cleaned_total = sum(
    len(sentences)
    for sentences in cleaned_corpus.values()
)

print("Total characters:", len(cleaned_corpus))
print("Original sentences:", original_total)
print("Cleaned sentences:", cleaned_total)
print("Removed sentences:", removed_count)
print("Modified sentences:", modified_count)

print(
    "Characters affected:",
    len({
        entry["character"]
        for entry in cleaning_log
    })
)

print(
    "Corpus retention:",
    f"{cleaned_total / original_total * 100:.3f}%"
)

print("\nCleaned corpus saved to:", output_path)
print("Cleaning log saved to:", audit_path)