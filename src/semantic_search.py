"""Semantic retrieval of approved translation memory entries."""
import argparse
import math
from translation_memory import load_translation_memory, get_approved_translations

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def cosine_similarity(a, b):
    """Return cosine similarity; zero vectors have score zero."""
    if len(a) != len(b):
        raise ValueError("Embedding dimensions must match")
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if not norm_a or not norm_b:
        return 0.0
    return max(-1.0, min(1.0, sum(x * y for x, y in zip(a, b)) / (norm_a * norm_b)))


class SemanticSearch:
    """Encode approved source sentences once and reuse them across queries."""

    def __init__(self, translation_memory, model=None):
        self.entries = [
            entry for entry in get_approved_translations(translation_memory)
            if entry["English"].strip()
        ]
        self.model = model
        self.embeddings = []
        if self.entries:
            if self.model is None:
                from sentence_transformers import SentenceTransformer
                self.model = SentenceTransformer(MODEL_NAME)
            self.embeddings = self.model.encode(
                [entry["English"] for entry in self.entries]
            ).tolist()

    def search(self, query, top_k=5, threshold=0.5, genre=""):
        """Return (entry, cosine score) pairs, highest score first."""
        if top_k < 0:
            raise ValueError("top_k must be nonnegative")
        if not -1 <= threshold <= 1:
            raise ValueError("threshold must be between -1 and 1")
        if not query.strip() or not self.entries or top_k == 0:
            return []
        query_vector = self.model.encode([query.strip()]).tolist()[0]
        results = []
        for entry, vector in zip(self.entries, self.embeddings):
            if genre.strip() and entry["Genre"].strip().casefold() != genre.strip().casefold():
                continue
            score = cosine_similarity(query_vector, vector)
            if score >= threshold:
                results.append((entry, score))
        return sorted(results, key=lambda item: item[1], reverse=True)[:top_k]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--threshold", type=float, default=0.5)
    parser.add_argument("--genre", default="")
    args = parser.parse_args()
    query = args.query if args.query is not None else input("Enter an English sentence: ")
    searcher = SemanticSearch(load_translation_memory())
    results = searcher.search(query, args.top_k, args.threshold, args.genre)
    if not results:
        print("No matching approved translations.")
    for entry, score in results:
        print(f"{score:.4f} | {entry['English']} -> {entry['Turkish']}")
        print(f"  Genre: {entry['Genre']} | Context: {entry['Context']} | Status: {entry['Status']}")


if __name__ == "__main__":
    main()
