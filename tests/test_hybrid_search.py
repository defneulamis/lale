import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from hybrid_search import HybridSearch, fuse_rankings
from semantic_search import SemanticSearch


def entry(id, text, status="approved", genre="RPG"):
    return {"ID": id, "English": text, "Turkish": text,
            "Status": status, "Genre": genre}


class Vectors(list):
    def tolist(self):
        return list(self)


class FakeModel:
    def encode(self, texts):
        vectors = {"door": [1, 0], "quest": [0, 1], "entrance": [1, 0]}
        return Vectors(vectors[text] for text in texts)


class TestHybrid(unittest.TestCase):
    def test_fusion_rewards_agreement(self):
        a, b, c = entry("a", "a"), entry("b", "b"), entry("c", "c")
        results = fuse_rankings([[(a, 1), (b, .8)], [(c, 1), (b, .8)]])
        self.assertEqual(results[0][0]["ID"], "b")
        self.assertEqual(len(results), 3)

    def test_deduplicates_and_limits(self):
        a = entry("a", "a")
        self.assertEqual(fuse_rankings([[(a, 1), (a, 1)]], 1), [(a, 1/61)])
        self.assertEqual(fuse_rankings([[(a, 1)]], 0), [])

    def test_semantic_only_and_approved_filter(self):
        memory = [entry("1", "door"), entry("2", "quest", genre="UI"),
                  entry("3", "draft", status="draft")]
        searcher = HybridSearch(memory, SemanticSearch(memory, FakeModel()))
        results = searcher.search("entrance", fuzzy_threshold=1, genre="RPG")
        self.assertEqual([e["ID"] for e, _ in results], ["1"])
        self.assertEqual(searcher.search("entrance", fuzzy_threshold=1, genre="UI"), [])
        self.assertEqual(searcher.search(" "), [])
        self.assertEqual(searcher.search("entrance", top_k=0), [])

    def test_empty_memory(self):
        self.assertEqual(HybridSearch([]).search("door"), [])

    def test_invalid_settings(self):
        with self.assertRaises(ValueError):
            HybridSearch([]).search("door", top_k=-1)
