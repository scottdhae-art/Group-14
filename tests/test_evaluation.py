import unittest

from modules.evaluation import evaluate_question


class TestEvaluationMetrics(unittest.TestCase):

    # ==================================================
    # TEST 1: PERFECT RETRIEVAL
    # ==================================================

    def test_perfect_retrieval(self):

        result = evaluate_question(
            ["P1", "P2", "P3"],
            ["P1", "P2", "P3"],
            k=3
        )

        self.assertAlmostEqual(result["precision"], 1.0)
        self.assertAlmostEqual(result["recall"], 1.0)
        self.assertEqual(result["hit"], 1)
        self.assertAlmostEqual(result["reciprocal_rank"], 1.0)

    # ==================================================
    # TEST 2: NO RELEVANT RETRIEVAL
    # ==================================================

    def test_no_relevant_retrieval(self):

        result = evaluate_question(
            ["P4", "P5", "P6"],
            ["P1", "P2"],
            k=3
        )

        self.assertAlmostEqual(result["precision"], 0.0)
        self.assertAlmostEqual(result["recall"], 0.0)
        self.assertEqual(result["hit"], 0)
        self.assertAlmostEqual(result["reciprocal_rank"], 0.0)

    # ==================================================
    # TEST 3: PARTIAL PRECISION
    # ==================================================

    def test_partial_precision(self):

        result = evaluate_question(
            ["P1", "P4", "P2"],
            ["P1", "P2"],
            k=3
        )

        self.assertAlmostEqual(
            result["precision"],
            2 / 3
        )

    # ==================================================
    # TEST 4: PARTIAL RECALL
    # ==================================================

    def test_partial_recall(self):

        result = evaluate_question(
            ["P1", "P4", "P5"],
            ["P1", "P2"],
            k=3
        )

        self.assertAlmostEqual(
            result["recall"],
            0.5
        )

    # ==================================================
    # TEST 5: SUCCESSFUL HIT
    # ==================================================

    def test_successful_hit(self):

        result = evaluate_question(
            ["P4", "P1", "P5"],
            ["P1"],
            k=3
        )

        self.assertEqual(result["hit"], 1)

    # ==================================================
    # TEST 6: UNSUCCESSFUL HIT
    # ==================================================

    def test_unsuccessful_hit(self):

        result = evaluate_question(
            ["P4", "P5", "P6"],
            ["P1"],
            k=3
        )

        self.assertEqual(result["hit"], 0)

    # ==================================================
    # TEST 7: RECIPROCAL RANK AT POSITION ONE
    # ==================================================

    def test_reciprocal_rank_first_position(self):

        result = evaluate_question(
            ["P1", "P4", "P5"],
            ["P1"],
            k=3
        )

        self.assertAlmostEqual(
            result["reciprocal_rank"],
            1.0
        )

    # ==================================================
    # TEST 8: RECIPROCAL RANK AT POSITION TWO
    # ==================================================

    def test_reciprocal_rank_second_position(self):

        result = evaluate_question(
            ["P4", "P1", "P5"],
            ["P1"],
            k=3
        )

        self.assertAlmostEqual(
            result["reciprocal_rank"],
            0.5
        )

    # ==================================================
    # TEST 9: RECIPROCAL RANK AT POSITION THREE
    # ==================================================

    def test_reciprocal_rank_third_position(self):

        result = evaluate_question(
            ["P4", "P5", "P1"],
            ["P1"],
            k=3
        )

        self.assertAlmostEqual(
            result["reciprocal_rank"],
            1 / 3
        )

    # ==================================================
    # TEST 10: EMPTY RETRIEVAL RESULTS
    # ==================================================

    def test_empty_retrieval_results(self):

        result = evaluate_question(
            [],
            ["P1"],
            k=3
        )

        self.assertAlmostEqual(result["precision"], 0.0)
        self.assertAlmostEqual(result["recall"], 0.0)
        self.assertEqual(result["hit"], 0)
        self.assertAlmostEqual(result["reciprocal_rank"], 0.0)

    # ==================================================
    # TEST 11: TOP-K BOUNDARY
    # ==================================================

    def test_top_k_boundary(self):

        result = evaluate_question(
            ["P4", "P5", "P1"],
            ["P1"],
            k=2
        )

        self.assertAlmostEqual(result["precision"], 0.0)
        self.assertAlmostEqual(result["recall"], 0.0)
        self.assertEqual(result["hit"], 0)
        self.assertAlmostEqual(result["reciprocal_rank"], 0.0)

    # ==================================================
    # TEST 12: FEWER RESULTS THAN K
    # ==================================================

    def test_fewer_results_than_k(self):

        result = evaluate_question(
            ["P1"],
            ["P1"],
            k=3
        )

        self.assertAlmostEqual(
            result["precision"],
            1 / 3
        )

        self.assertAlmostEqual(result["recall"], 1.0)
        self.assertEqual(result["hit"], 1)
        self.assertAlmostEqual(result["reciprocal_rank"], 1.0)


if __name__ == "__main__":

    unittest.main()
