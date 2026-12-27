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

## Inspect individual queries

Add `--details` to see the ranked English and Turkish pairs, their IDs and
raw scores, and the first relevant rank or a miss. For negative queries,
any suggestion counts as a false positive. Ambiguous queries appear as
`not scored` and do not affect the summary.

    python src/evaluate_retrieval.py --method fuzzy --top-k 3 --details
    python src/evaluate_retrieval.py --method all --top-k 3 --details

The fuzzy-only run needs no model download. At the default threshold of
0.5, "The door is not locked." retrieves "The door is locked." first
(0.904762). The high score reflects shared characters, not agreement about
whether the door is locked. Compare the order for "The entrance is shut."
without treating "shut" and "locked" as synonyms.

Fuzzy ratios, cosine similarities and RRF scores use different scales.
Compare ranks and relevance labels across methods, not raw scores.

## Limitations

The pilot uses five positive queries, three negative queries and one excluded
ambiguous query. Labels and new draft translations are synthetic, AI-assisted
examples, not independently validated human annotations. Only three existing
approved entries are indexed. The eight new translations remain drafts.
This is a smoke-test benchmark, not evidence of generalization.
Thresholds are provisional and should be tuned on a separate development set.
The original pilot was initially untested. Subsequent hybrid-search development ran all 29 offline unit tests successfully (Python 3.12.16). A fuzzy-only smoke test at k=3 and threshold 0.5 returned precision 0.3333, recall 1.0, MRR 0.9 and negative-query false-positive rate 0.6667. The real semantic and hybrid models have not been evaluated here.

## After finals

1. Read semantic_search.py and explain embeddings and cosine similarity.
2. Read evaluate_retrieval.py and calculate the metrics by hand for one query.
3. Review the new Turkish translations and relevance labels before approving any.
4. Run tests and record both methods' outputs and dependency versions.
5. Expand the corpus and create independent development and test query sets.
6. Study hard negatives, especially negation, antonyms and game context.
7. Consider hybrid retrieval only after establishing the baselines.

## Experimental hybrid retrieval

The hybrid search combines two ranked lists using reciprocal rank fusion (RRF).
For an item at rank r, add 1 / (60 + r) to its score for each list that
contains it. An item supported by both methods can rank higher than one
supported by only one. The constant 60 and the separate fuzzy and semantic
thresholds are provisional. RRF is a ranking rule, not a correctness
probability or a negation detector.

Run fuzzy only (no model download) or all three methods:

    python src/evaluate_retrieval.py --method fuzzy --top-k 3
    python src/evaluate_retrieval.py --method all --top-k 3

The benchmark remains tied to the current three approved entries. If you
approve new entries, review the relevance labels before comparing results.
Compare methods at fixed settings, then tune on a separate development set.
Do not claim improvement from the pilot alone.
