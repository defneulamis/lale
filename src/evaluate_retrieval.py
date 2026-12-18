"""Evaluate retrieval against manually specified relevance labels."""
import argparse
import csv
from pathlib import Path
from statistics import mean
from translation_memory import load_translation_memory, find_similar_translations
from semantic_search import SemanticSearch
from hybrid_search import HybridSearch

BENCHMARK = Path(__file__).resolve().parent.parent / "data" / "retrieval_benchmark.csv"


def query_metrics(retrieved, relevant, k):
    """Return precision@k, recall@k and reciprocal rank for positive queries."""
    if k <= 0 or not relevant:
        raise ValueError("Positive k and nonempty relevance labels required")
    ranked = retrieved[:k]
    hits = len(set(ranked) & relevant)
    rr = next((1 / rank for rank, item in enumerate(ranked, 1)
               if item in relevant), 0.0)
    return hits / k, hits / len(relevant), rr


def evaluate(rows, retrieve, k):
    positives, negatives = [], []
    for row in rows:
        if row["Category"] == "ambiguous":
            continue
        relevant = set(row["RelevantIDs"].split(";")) - {""}
        ids = [entry["ID"] for entry, _ in retrieve(row["Query"])][:k]
        if relevant:
            positives.append(query_metrics(ids, relevant, k))
        else:
            negatives.append(bool(ids))
    return {
        "precision_at_k": mean(x[0] for x in positives) if positives else None,
        "recall_at_k": mean(x[1] for x in positives) if positives else None,
        "mrr_at_k": mean(x[2] for x in positives) if positives else None,
        "negative_query_false_positive_rate": mean(negatives) if negatives else None,
        "positive_queries": len(positives),
        "negative_queries": len(negatives),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--method", choices=["all", "fuzzy", "semantic", "hybrid"], default="all")
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument("--fuzzy-threshold", type=float, default=0.5)
    parser.add_argument("--semantic-threshold", type=float, default=0.5)
    args = parser.parse_args()
    if args.top_k <= 0 or not 0 <= args.fuzzy_threshold <= 1 or not -1 <= args.semantic_threshold <= 1:
        parser.error("Invalid top-k or threshold")
    memory = load_translation_memory()
    with BENCHMARK.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    methods = {}
    if args.method in ("all", "fuzzy"):
        methods["Fuzzy"] = lambda q: find_similar_translations(q, memory, args.fuzzy_threshold)
    if args.method in ("all", "semantic", "hybrid"):
        semantic = SemanticSearch(memory)
        if args.method in ("all", "semantic"):
            methods["Semantic"] = lambda q: semantic.search(q, args.top_k, args.semantic_threshold)
        if args.method in ("all", "hybrid"):
            hybrid = HybridSearch(memory, semantic)
            methods["Hybrid"] = lambda q: hybrid.search(q, args.top_k, args.fuzzy_threshold, args.semantic_threshold)
    for name, retrieve in methods.items():
        print(name, evaluate(rows, retrieve, args.top_k))


if __name__ == "__main__":
    main()
