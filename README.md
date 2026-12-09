## Lale

A community-driven Turkish game localization research project.
This project aims to build consistent Turkish translations for video game terminology and make high quality Turkish localization more accessible for developers, translators.

Created by Defne Ulamış. 

### Semantic Translation Memory

Install dependencies (Python 3.10+ recommended):

```bash
python -m pip install -r requirements.txt
```

From the repository root:

```bash
python src/semantic_search.py "The entrance is shut." --top-k 3 --threshold 0.5
python src/semantic_search.py "Your mission is finished." --genre RPG
python -m unittest discover -s tests
```

The first semantic search downloads the multilingual MiniLM model.
Only approved entries are indexed. Results include the original English,
stored Turkish translation, context, genre and cosine similarity.
Scores range from -1 to 1 and are not probabilities or guarantees of
translation correctness. The default threshold of 0.5 is provisional,
not calibrated on a localization benchmark.

The existing fuzzy search remains available via
`python src/translation_memory.py`.
Unit tests use a fake embedding model and require no model download.
Semantic retrieval suggests existing translations for human review;
it does not generate or automatically approve translations.
