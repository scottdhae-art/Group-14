import math
import unittest

from modules.tfidf import TfidfVectorizer, content_terms, cosine_similarity
from modules.vector_retrieval import ProviderIndex


class TestTfidf(unittest.TestCase):
    def test_vocabulary_document_frequency_and_raw_term_counts(self):
        vectorizer = TfidfVectorizer(["Water water meters", "water pipes"])
        rare_weight = 1 + math.log(3 / 2)
        self.assertEqual(vectorizer.vocabulary, ("meters", "pipes", "water"))
        self.assertEqual(vectorizer.inverse_document_frequencies, (rare_weight, rare_weight, 1.0))
        self.assertEqual(vectorizer.transform("WATER, water & meters."), (rare_weight, 0.0, 2.0))
        self.assertEqual(vectorizer.transform("water unknown pipes"), (0.0, rare_weight, 1.0))

    def test_shared_normalization_and_numbers(self):
        self.assertEqual(content_terms("Can I conserve WATER with 2 taps?"), ("reduce", "water", "2", "taps"))
        vectorizer = TfidfVectorizer(["Air-conditioning", "Checking cables"])
        self.assertEqual(vectorizer.transform("a/c"), vectorizer.transform("Air conditioner"))

    def test_empty_corpus_input_and_unknown_terms(self):
        self.assertEqual(TfidfVectorizer([]).transform("water"), ())
        self.assertEqual(TfidfVectorizer(["", "and the"]).vocabulary, ())
        vectorizer = TfidfVectorizer(["water"])
        self.assertEqual(vectorizer.transform(" "), (0.0,))
        self.assertEqual(vectorizer.transform("electricity"), (0.0,))
        with self.assertRaises(TypeError):
            vectorizer.transform(None)

    def test_order_of_documents_does_not_change_weights(self):
        texts = ["water meters", "cables", "water pipes"]
        self.assertEqual(TfidfVectorizer(texts).transform("water pipes"),
                         TfidfVectorizer(reversed(texts)).transform("water pipes"))


class TestCosine(unittest.TestCase):
    def test_known_angle_and_scaled_parallel_vectors(self):
        self.assertAlmostEqual(cosine_similarity((3, 4), (1, 0)), 0.6)
        self.assertEqual(cosine_similarity((1, 2), (3, 6)), 1.0)
        self.assertEqual(cosine_similarity((1, 2), (-3, -6)), -1.0)
        self.assertEqual(cosine_similarity((1, 0), (0, 1)), 0.0)

    def test_empty_and_zero_vectors(self):
        self.assertEqual(cosine_similarity((), ()), 0.0)
        self.assertEqual(cosine_similarity((0, 0), (1, 2)), 0.0)

    def test_invalid_dimension_and_nonfinite_values(self):
        with self.assertRaisesRegex(ValueError, "dimension"):
            cosine_similarity((0,), (0, 0))
        with self.assertRaisesRegex(ValueError, "finite"):
            cosine_similarity((math.inf,), (1,))


def passage(passage_id, provider, text):
    return {"passage_id": passage_id, "provider": provider, "text": text, "page": 4}


class TestProviderIndex(unittest.TestCase):
    def test_rank_top_k_metadata_and_zero_exclusion(self):
        high = passage("3", "JPS", "electricity usage")
        low = passage("2", "JPS", "electricity meters meters")
        unrelated = passage("1", "JPS", "cables")
        index = ProviderIndex([unrelated, low, high])
        result = index.retrieve("electricity usage", " jps ", top_k=1)
        self.assertEqual(result, [{**high, "score": 1.0}])
        self.assertEqual([p["passage_id"] for p in index.retrieve("electricity usage", "JPS")], ["3", "2"])
        self.assertNotIn("score", high)

    def test_other_providers_do_not_change_scores_or_appear_in_results(self):
        local = passage("local", "NWC", "water pipes")
        foreign = passage("foreign", "FLOW", "water water")
        solo = ProviderIndex([local]).retrieve("water", "NWC")
        combined = ProviderIndex([foreign, local]).retrieve("water", "NWC")
        self.assertEqual(solo, combined)
        self.assertEqual([match["passage_id"] for match in combined], ["local"])

    def test_ties_have_stable_passage_id_order(self):
        high_id = passage("Z", "FLOW", "cable")
        low_id = passage("A", "FLOW", "cable")
        for rows in ([high_id, low_id], [low_id, high_id]):
            result = ProviderIndex(rows).retrieve("cable", "FLOW", top_k=1)
            self.assertEqual(result[0]["passage_id"], "A")

    def test_empty_provider_unknown_query_and_invalid_inputs(self):
        index = ProviderIndex([passage("local", "JPS", "meter")])
        self.assertEqual(index.retrieve("water", "JPS"), [])
        self.assertEqual(index.retrieve("meter", "NWC"), [])
        self.assertEqual(index.retrieve("", "JPS"), [])
        for invalid_k in (0, -1, True, 1.5):
            with self.subTest(top_k=invalid_k), self.assertRaises(ValueError):
                index.retrieve("meter", "JPS", top_k=invalid_k)
        with self.assertRaises(ValueError):
            index.retrieve("meter", "Unknown")
