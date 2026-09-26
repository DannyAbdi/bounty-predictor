import json
import pandas as pd
from pathlib import Path

corpus_path = Path("data/character_corpus_cleaned.json")
labels_path = Path("data/bounty_labels.csv")

# Load character corpus and bounty labels
with open(corpus_path, "r", encoding="utf-8") as f:
    corpus = json.load(f)

labels = pd.read_csv(labels_path)

# Construct labelled dataset
dataset = []

for _, row in labels.iterrows():
    character = row["character"]
    bounty = row["bounty"]

    if character not in corpus:
        print(f"Missing character: {character}")
        continue

    sentences = corpus[character]
    text = " ".join(sentences)

    dataset.append({
        "character": character,
        "bounty": bounty,
        "sentence_count": len(sentences),
        "word_count": len(text.split()),
        "text": text
    })

df = pd.DataFrame(dataset)

# Inspect dataset
print("Total characters:", len(corpus))
print("Labelled characters:", len(labels))
print("Matched characters:", len(df))

print(df.drop(columns=["text"]))

# Dataset validation
print("\nDataset validation")

print("Duplicate characters:", df["character"].duplicated().sum())
print("Missing bounties:", df["bounty"].isna().sum())
print("Invalid bounties:", (df["bounty"] <= 0).sum())
print("Empty corpora:", (df["sentence_count"] == 0).sum())
print("Identical documents:", df["text"].duplicated().sum())

# Identify characters with limited textual information
print("\nCharacters with fewer than 10 sentences:")

print(
    df.loc[
        df["sentence_count"] < 10,
        ["character", "bounty", "sentence_count", "word_count"]
    ]
)

# Save final labelled dataset
output_path = Path("data/bounty_dataset.csv")

df.to_csv(output_path, index=False)

print("\nDataset saved to:", output_path)