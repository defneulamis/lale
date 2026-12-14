# Retrieval evaluation — pilot

Research question: How do fuzzy and multilingual semantic retrieval compare
when suggesting existing English-to-Turkish game translations?

## Run

From the repository root, install requirements and run:

    python -m unittest discover -s tests
    python src/evaluate_retrieval.py --top-k 3

Precision@k is the number of relevant retrieved entries divided by k.
Recall@k is the fraction of relevant entries retrieved.
MRR@k averages the reciprocal rank of the first relevant result (zero for a miss).
Negative-query false-positive rate measures how often a query with no approved
relevant translation receives any suggestion. Metrics are macro-averaged.
Ambiguous queries are excluded pending annotation.

## Limitations

The pilot uses five positive queries, three negative queries and one excluded
ambiguous query. Labels and new draft translations are synthetic, AI-assisted
examples, not independently validated human annotations. Only three existing
approved entries are indexed. The eight new translations remain drafts.
This is a smoke-test benchmark, not evidence of generalization.
Thresholds are provisional and should be tuned on a separate development set.
No experiments or unit tests were executed when preparing this change.

## After finals

1. Read semantic_search.py and explain embeddings and cosine similarity.
2. Read evaluate_retrieval.py and calculate the metrics by hand for one query.
3. Review the new Turkish translations and relevance labels before approving any.
4. Run tests and record both methods' outputs and dependency versions.
5. Expand the corpus and create independent development and test query sets.
6. Study hard negatives, especially negation, antonyms and game context.
7. Consider hybrid retrieval only after establishing the baselines.
