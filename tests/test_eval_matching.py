import unittest

from src import eval_matching


class TestEvalMatching(unittest.TestCase):
    def test_compute_retrieval_metrics_top1_top5_mrr(self):
        ranked = [
            [10, 20, 30, 40, 50],  # rank 1
            [11, 20, 30, 40, 50],  # rank 2
            [1, 2, 3, 4, 5],       # miss
            [9, 8, 7, 6, 40],      # rank 5
        ]
        true_ids = [10, 20, 99, 40]
        m = eval_matching.compute_retrieval_metrics(ranked, true_ids, ks=(1, 5))
        self.assertEqual(m["n_queries"], 4)
        self.assertAlmostEqual(m["top1"], 0.25, places=6)
        self.assertAlmostEqual(m["top5"], 0.75, places=6)
        self.assertAlmostEqual(m["mrr"], (1.0 + 0.5 + 0.0 + 0.2) / 4.0, places=6)

    def test_compute_roc_auc_perfect_and_random(self):
        self.assertAlmostEqual(
            eval_matching.compute_roc_auc([0.9, 0.85, 0.8], [0.5, 0.4, 0.3]),
            1.0,
            places=6,
        )
        self.assertAlmostEqual(
            eval_matching.compute_roc_auc([0.5, 0.5], [0.5, 0.5]),
            0.5,
            places=6,
        )

    def test_tune_similarity_threshold_separates_in_and_out(self):
        in_scores = [0.92, 0.88, 0.84, 0.80, 0.78, 0.62]
        in_correct = [True, True, True, True, True, False]
        out_scores = [0.68, 0.64, 0.60, 0.55, 0.52, 0.48]

        res = eval_matching.tune_similarity_threshold(
            in_scores,
            out_scores,
            thresholds=[0.50, 0.60, 0.70, 0.75, 0.80, 0.90],
            max_fpr=0.05,
            in_correct_mask=in_correct,
        )
        self.assertGreater(res["roc_auc"], 0.9)
        self.assertEqual(res["best_safe"]["fpr_out"], 0.0)
        self.assertIn(res["best_safe"]["threshold"], (0.70, 0.75))
        self.assertGreaterEqual(res["best_f1"]["f1"], 0.9)

    def test_summarize_dip_comparison(self):
        rows = eval_matching.summarize_dip_comparison(
            {"style_top1": 0.51, "match_cnn_top1": 0.09},
            {"style_top1": 0.53, "match_cnn_top1": 0.56},
        )
        by_metric = {r["metric"]: r for r in rows}
        self.assertAlmostEqual(by_metric["match_cnn_top1"]["delta"], 0.47, places=4)
        self.assertAlmostEqual(by_metric["style_top1"]["delta"], 0.02, places=4)

    def test_summarize_by_condition_groups_metrics(self):
        records = [
            {"condition": "angle", "style_top1": 1, "match_cnn_top1": 1, "match_cnn_top5": 1},
            {"condition": "angle", "style_top1": 0, "match_cnn_top1": 1, "match_cnn_top5": 1},
            {"condition": "glare", "style_top1": 0, "match_cnn_top1": 0, "match_cnn_top5": 1},
        ]
        rows = eval_matching.summarize_by_condition(records)
        by_cond = {r["condition"]: r for r in rows}
        self.assertEqual(by_cond["angle"]["count"], 2)
        self.assertAlmostEqual(by_cond["angle"]["style_top1"], 0.5, places=4)
        self.assertAlmostEqual(by_cond["angle"]["match_cnn_top1"], 1.0, places=4)
        self.assertEqual(by_cond["glare"]["count"], 1)
        self.assertAlmostEqual(by_cond["glare"]["match_cnn_top5"], 1.0, places=4)



if __name__ == "__main__":
    unittest.main()
