# Lale 🌷

Lale is an early-stage English-to-Turkish game localization toolkit and NLP research project created by Defne Ulamış. It helps translators retrieve terminology and previously approved translations while leaving final translation decisions to people.

## Current features

- Bilingual glossary lookup with Turkish casing normalization and genre filtering.
- Translation memory using exact/substring and fuzzy retrieval.
- Semantic retrieval using multilingual MiniLM sentence embeddings.
- Experimental hybrid retrieval combining fuzzy and semantic rankings.
- A small synthetic benchmark for comparing retrieval methods.

## Getting started

Python 3.10+ recommended. From the repository root:

```bash
python -m pip install -r requirements.txt
python src/glossary_search.py
python src/semantic_search.py "The entrance is shut." --top-k 3
python src/hybrid_search.py "The entrance is shut." --top-k 3
python -m unittest discover -s tests
```

The first semantic or hybrid query downloads a pretrained multilingual
MiniLM model from Hugging Face. No paid API is required. Fuzzy search
(`python src/translation_memory.py`) and the unit tests work without that
model download. Only approved translation entries are retrieved.
Cosine and reciprocal rank fusion scores are ranking signals, not
probabilities of translation correctness.

## Research

```bash
python src/evaluate_retrieval.py --method fuzzy --top-k 3
python src/evaluate_retrieval.py --method all --top-k 3
```

See [the evaluation guide](docs/retrieval_evaluation.md) for metric definitions,
limitations and the next experiment plan.

The pilot dataset is tiny and synthetic; it does not establish real-world
translation quality or demonstrate that hybrid search is better.
New examples are drafts pending human review. Lale uses pretrained models;
it has not trained its own language model.

## Feedback

Feedback from Turkish translators, game developers and NLP learners is welcome
through GitHub issues. Please include a short original or permission-cleared
example, the context, and why a suggested translation is appropriate or not.
Do not upload proprietary game scripts or private translation memories.

This project's development includes AI-assisted coding and example generation.
The goal is to learn, review the implementation and investigate retrieval
quality systematically.

## Roadmap

- Expand and human-review the translation corpus and benchmark.
- Measure fuzzy, semantic and hybrid retrieval with held-out queries.
- Explore context-aware ranking, terminology consistency and translator workflows.
- Investigate retrieval-augmented generation only after establishing baselines.

The repository is public; an explicit project license has not yet been selected.
