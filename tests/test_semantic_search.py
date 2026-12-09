import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from semantic_search import SemanticSearch, cosine_similarity
from translation_memory import find_similar_translations


class Vectors(list):
    def tolist(self):
        return list(self)


class FakeModel:
    def encode(self, texts):
        vectors = {"locked": [1, 0], "quest": [0, 1],
                   "draft": [1, 0], "entrance": [1, 0]}
        return Vectors(vectors[text] for text in texts)


class TestSemanticSearch(unittest.TestCase):
    def setUp(self):
        self.memory = [
            {"English": "locked", "Turkish": "Kilitli", "Genre": "RPG", "Status": "approved"},
            {"English": "quest", "Turkish": "Görev", "Genre": "UI", "Status": "approved"},
            {"English": "draft", "Turkish": "Taslak", "Genre": "RPG", "Status": "draft"},
        ]
        self.searcher = SemanticSearch(self.memory, FakeModel())

    def test_ranking_and_draft_exclusion(self):
        results = self.searcher.search("entrance", threshold=0)
        self.assertEqual([entry["English"] for entry, _ in results], ["locked", "quest"])
        self.assertAlmostEqual(results[0][1], 1)

    def test_threshold(self):
        self.assertEqual(len(self.searcher.search("entrance")), 1)

    def test_top_k(self):
        self.assertEqual(len(self.searcher.search("entrance", top_k=1, threshold=0)), 1)
        self.assertEqual(self.searcher.search("entrance", top_k=0), [])

    def test_genre(self):
        self.assertEqual(self.searcher.search("entrance", genre="UI"), [])
        self.assertEqual(len(self.searcher.search("entrance", genre="rpg")), 1)

    def test_blank_query(self):
        self.assertEqual(self.searcher.search("  "), [])
        self.assertEqual(find_similar_translations(" ", self.memory), [])

    def test_empty_memory(self):
        self.assertEqual(SemanticSearch([]).search("entrance"), [])

    def test_invalid_parameters(self):
        with self.assertRaises(ValueError):
            self.searcher.search("entrance", top_k=-1)
        with self.assertRaises(ValueError):
            self.searcher.search("entrance", threshold=2)

    def test_cosine(self):
        self.assertAlmostEqual(cosine_similarity([1, 0], [-1, 0]), -1)
        self.assertEqual(cosine_similarity([0, 0], [1, 0]), 0)
        with self.assertRaises(ValueError):
            cosine_similarity([1], [1, 0])


if __name__ == "__main__":
    unittest.main()
