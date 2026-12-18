"""Combine fuzzy and semantic retrieval using reciprocal rank fusion."""
import argparse
from semantic_search import SemanticSearch
from translation_memory import load_translation_memory, find_similar_translations


def fuse_rankings(rankings, top_k=5, rank_constant=60):
    """Return unique entries ranked by the sum of reciprocal ranks."""
    if top_k < 0 or rank_constant <= 0:
        raise ValueError("Invalid result limit or rank constant")
    entries, scores = {}, {}
    for ranking in rankings:
        seen = set()
        for rank, (entry, _) in enumerate(ranking, 1):
            entry_id = entry["ID"]
            if entry_id in seen:
                continue
            seen.add(entry_id)
            entries[entry_id] = entry
            scores[entry_id] = scores.get(entry_id, 0.0) + 1 / (rank_constant + rank)
    ordered = sorted(scores, key=lambda key: (-scores[key], key))
    return [(entries[key], scores[key]) for key in ordered[:top_k]]


class HybridSearch:
    """Reuse a semantic index and fuse both retrieval methods per query."""

    def __init__(self, memory, semantic=None):
        self.memory = memory
        self.semantic = semantic if semantic is not None else SemanticSearch(memory)

    def search(self, query, top_k=5, fuzzy_threshold=0.5,
               semantic_threshold=0.5, genre=""):
        if top_k < 0 or not 0 <= fuzzy_threshold <= 1 or not -1 <= semantic_threshold <= 1:
            raise ValueError("Invalid result limit or threshold")
        if not query.strip() or top_k == 0:
            return []
        candidates = [
            entry for entry in self.memory
            if entry["English"].strip()
            and (not genre.strip() or entry["Genre"].strip().casefold() == genre.strip().casefold())
        ]
        fuzzy = find_similar_translations(query, candidates, fuzzy_threshold)
        semantic = self.semantic.search(query, len(self.memory), semantic_threshold, genre)
        return fuse_rankings([fuzzy, semantic], top_k)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--fuzzy-threshold", type=float, default=0.5)
    parser.add_argument("--semantic-threshold", type=float, default=0.5)
    parser.add_argument("--genre", default="")
    args = parser.parse_args()
    try:
        results = HybridSearch(load_translation_memory()).search(
            args.query, args.top_k, args.fuzzy_threshold, args.semantic_threshold, args.genre)
    except ValueError as error:
        parser.error(str(error))
    if not results:
        print("No matching approved translations.")
    for entry, score in results:
        print(f"RRF {score:.6f} | {entry['English']} -> {entry['Turkish']}")
        print(f"  Genre: {entry['Genre']} | Context: {entry['Context']}")


if __name__ == "__main__":
    main()
