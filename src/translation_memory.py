import csv
import difflib
from pathlib import Path

def load_translation_memory():
    with open(
        Path(__file__).resolve().parent.parent / "data" / "translation_memory.csv",
        "r",
        encoding="utf-8"
    ) as file:

        translation_memory = list(csv.DictReader(file))

    return translation_memory
def get_approved_translations(translation_memory):
    approved_translations = []

    for entry in translation_memory:
        if entry["Status"].strip().lower() == "approved":
            approved_translations.append(entry)

    return approved_translations

def search_translation(search_text, translation_memory):
    if search_text.strip() == "":
        return []
    
    results = []

    for entry in translation_memory:
        if search_text.lower() in entry["English"].lower():
            if entry["Status"].strip().lower() == "approved":
                results.append(entry)

    return results
def find_similar_translations(search_text, translation_memory, threshold=0.5):
    if not search_text.strip():
        return []
    results = []

    for entry in translation_memory:
        if entry["Status"].strip().lower() == "approved":

            similarity = difflib.SequenceMatcher(
                None,
                search_text.lower().strip(),
                entry["English"].lower().strip()
            ).ratio()

            if similarity >= threshold:
                results.append((entry, similarity))

    results.sort(key=lambda result: result[1], reverse=True)

    return results

if __name__ == "__main__":
    memory = load_translation_memory()

    search_text = input("Enter an English sentence: ")

    results = find_similar_translations(search_text, memory)

    for entry, score in results:
        print(
            entry["English"],
            "->",
            entry["Turkish"],
            "| Similarity:",
            round(score * 100, 2),
            "%"
        )
