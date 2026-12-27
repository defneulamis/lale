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


def print_details(row, results, relevant):
    """Show the candidates without treating scores as translation confidence."""
    category = row["Category"]
    if category == "ambiguous":
        outcome = "not scored"
    elif not relevant:
        outcome = "false positive" if results else "correct abstention"
    else:
        rank = next((i for i, (entry, _) in enumerate(results, 1)
                     if entry["ID"] in relevant), None)
        outcome = f"first hit at rank {rank}" if rank else "miss"
    print(f'[{category} | {outcome}] {row["Query"]}')
    if relevant:
        print("  Expected IDs:", ", ".join(sorted(relevant)))
    if not results:
        print("  No suggestions")
    for rank, (entry, score) in enumerate(results, 1):
        print(f"  {rank}. ID {entry['ID']} | {score:.6f} | "
              f"{entry['English']} -> {entry['Turkish']}")


def evaluate(rows, retrieve, k, details=False):
    positives, negatives = [], []
    for row in rows:
        ambiguous = row["Category"] == "ambiguous"
        if ambiguous and not details:
            continue
        relevant = {item.strip() for item in row["RelevantIDs"].split(";") if item.strip()}
        results = retrieve(row["Query"])[:k]
        if details:
            print_details(row, results, relevant)
        if ambiguous:
            continue
        if relevant:
            ids = [entry["ID"] for entry, _ in results]
            positives.append(query_metrics(ids, relevant, k))
        else:
            negatives.append(bool(results))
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
    parser.add_argument("--details", action="store_true",
                        help="Show ranked suggestions per query, including unscored ambiguous cases")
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
        if args.details:
            print(f"\n{name} results (top {args.top_k})")
        summary = evaluate(rows, retrieve, args.top_k, details=args.details)
        print(name, summary)


if __name__ == "__main__":
    main()
