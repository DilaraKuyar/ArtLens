import unittest

import numpy as np

from src import classical


class TestClassicalFeaturesAndSVM(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(42)

    def test_individual_feature_shapes_and_normalization(self):
        img = self.rng.integers(0, 256, size=(120, 160, 3), dtype=np.uint8)

        hsv = classical.extract_hsv_hist(img)
        self.assertEqual(hsv.shape, (32,))
        self.assertEqual(hsv.dtype, np.float32)
        # 3 kanalin her biri L1-normalize -> toplam ~3.0
        self.assertAlmostEqual(float(hsv.sum()), 3.0, places=4)

        lbp = classical.extract_lbp(img)
        self.assertEqual(lbp.shape, (18,))
        self.assertEqual(lbp.dtype, np.float32)
        self.assertAlmostEqual(float(lbp.sum()), 1.0, places=4)

        glcm = classical.extract_glcm(img)
        self.assertEqual(glcm.shape, (18,))
        self.assertEqual(glcm.dtype, np.float32)
        self.assertEqual(int(np.isnan(glcm).sum()), 0)

        combined = classical.extract_classical_features(img)
        self.assertEqual(combined.shape, (68,))
        self.assertEqual(combined.dtype, np.float32)
        self.assertEqual(int(np.isnan(combined).sum()), 0)

    def test_train_and_evaluate_svm_multiclass_with_top3(self):
        # 5 belirgin sinifta sentetik ozellikler
        n_classes = 5
        per_class = 12
        X_list, y_list = [], []
        for cls_idx in range(n_classes):
            center = np.zeros(20, dtype=np.float32)
            center[cls_idx * 4 : (cls_idx + 1) * 4] = 5.0
            samples = center + self.rng.normal(scale=0.5, size=(per_class, 20)).astype(np.float32)
            X_list.append(samples)
            y_list.extend([f"style_{cls_idx}"] * per_class)

        X = np.vstack(X_list)
        y = np.array(y_list)

        model = classical.train_classical_svm(X, y, C=1.0, random_state=42)
        res = classical.evaluate_classical_svm(model, X, y)

        self.assertIn("top3_accuracy", res)
        self.assertGreaterEqual(res["top3_accuracy"], res["accuracy"])
        self.assertGreater(res["accuracy"], 0.9)
        self.assertGreater(res["top3_accuracy"], 0.95)
        self.assertEqual(res["confusion_matrix"].shape, (n_classes, n_classes))
        self.assertEqual(len(res["labels"]), n_classes)

    def test_top3_with_fewer_than_3_classes(self):
        X = np.array([[0.0, 0.0], [0.1, 0.1], [5.0, 5.0], [5.1, 5.1]], dtype=np.float32)
        y = np.array(["a", "a", "b", "b"])
        model = classical.train_classical_svm(X, y, C=1.0, random_state=42)
        res = classical.evaluate_classical_svm(model, X, y)
        self.assertAlmostEqual(res["top3_accuracy"], 1.0, places=5)


if __name__ == "__main__":
    unittest.main()
