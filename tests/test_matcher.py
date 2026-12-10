import importlib.util
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from src import classical, matcher


class TestMatcherIndexAndSearch(unittest.TestCase):
    def setUp(self):
        matcher.clear_feature_index_cache()
        self.rng = np.random.default_rng(42)

    def tearDown(self):
        matcher.clear_feature_index_cache()

    def test_l2_normalize_1d_and_2d(self):
        vec = np.array([3.0, 4.0], dtype=np.float32)
        normed = matcher.l2_normalize(vec)
        self.assertAlmostEqual(float(np.linalg.norm(normed)), 1.0, places=6)
        self.assertAlmostEqual(float(normed[0]), 0.6, places=6)

        zero_vec = np.zeros(4, dtype=np.float32)
        self.assertTrue(np.allclose(matcher.l2_normalize(zero_vec), 0.0))

        mat = self.rng.normal(size=(10, 16)).astype(np.float32)
        normed_mat = matcher.l2_normalize(mat)
        norms = np.linalg.norm(normed_mat, axis=1)
        self.assertTrue(np.allclose(norms, 1.0, atol=1e-5))

    def test_search_nearest_exact_and_topk_ordering_with_float16_and_chunks(self):
        # 50 normalized 2048-D vectors stored as float16
        raw = np.abs(self.rng.normal(size=(50, 2048))).astype(np.float32)
        features = matcher.l2_normalize(raw).astype(np.float16)
        feature_ids = np.arange(1000, 1050, dtype=np.int64)

        target_pos = 37
        query = features[target_pos].astype(np.float32)

        top1 = matcher.search_nearest(query, features, feature_ids=feature_ids, top_k=1, chunk_size=12)
        self.assertEqual(len(top1), 1)
        self.assertEqual(top1[0][0], 1037)
        self.assertGreater(top1[0][1], 0.99)

        top5 = matcher.search_nearest(query, features, feature_ids=feature_ids, top_k=5, chunk_size=12)
        self.assertEqual(len(top5), 5)
        self.assertEqual(top5[0][0], 1037)
        scores = [s for _, s in top5]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertTrue(all(0.0 <= s <= 1.0 for s in scores))

    def test_search_nearest_without_feature_ids_uses_row_position(self):
        features = np.eye(4, dtype=np.float16)
        query = np.array([0.0, 0.0, 1.0, 0.0], dtype=np.float32)
        res = matcher.search_nearest(query, features, feature_ids=None, top_k=2)
        self.assertEqual(res[0][0], 2)
        self.assertAlmostEqual(res[0][1], 1.0, places=5)

    def test_load_feature_index_and_find_match_and_find_top_k(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            feat_path = Path(tmpdir) / "features.npy"
            ids_path = Path(tmpdir) / "feature_ids.npy"

            raw = np.abs(self.rng.normal(size=(20, 2048))).astype(np.float32)
            features = matcher.l2_normalize(raw).astype(np.float16)
            ids = np.array([500 + i * 3 for i in range(20)], dtype=np.int64)
            np.save(feat_path, features)
            np.save(ids_path, ids)

            dummy_img = np.zeros((64, 64, 3), dtype=np.uint8)
            query_vec = features[11].astype(np.float32)

            with (
                patch.dict(
                    os.environ,
                    {
                        "ARTLENS_FEATURES_PATH": str(feat_path),
                        "ARTLENS_FEATURE_IDS_PATH": str(ids_path),
                    },
                ),
                patch.object(matcher, "extract_resnet_feature", return_value=query_vec),
            ):
                idx, score = matcher.find_match(dummy_img)
                self.assertEqual(idx, int(ids[11]))
                self.assertIs(type(idx), int)
                self.assertIs(type(score), float)
                self.assertGreater(score, 0.99)

                top5 = matcher.find_top_k(dummy_img, k=5)
                self.assertEqual(len(top5), 5)
                self.assertEqual(top5[0][0], int(ids[11]))

    def test_load_feature_index_missing_and_mismatched_ids(self):
        missing = Path(tempfile.gettempdir()) / "nonexistent_artlens_features.npy"
        with self.assertRaises(FileNotFoundError):
            matcher.load_feature_index(features_path=missing)

        with tempfile.TemporaryDirectory() as tmpdir:
            feat_path = Path(tmpdir) / "features.npy"
            ids_path = Path(tmpdir) / "feature_ids.npy"
            np.save(feat_path, np.ones((5, 8), dtype=np.float16))
            np.save(ids_path, np.arange(3, dtype=np.int64))
            with self.assertRaises(ValueError):
                matcher.load_feature_index(features_path=feat_path, ids_path=ids_path)

    def test_load_feature_index_requires_feature_ids(self):
        # ID dosyası yoksa satır numarası idx sanılmamalı: açık bir hata verilmeli.
        with tempfile.TemporaryDirectory() as tmpdir:
            feat_path = Path(tmpdir) / "features.npy"
            np.save(feat_path, np.ones((5, 8), dtype=np.float16))
            with self.assertRaises(FileNotFoundError):
                matcher.load_feature_index(features_path=feat_path)

    @unittest.skipUnless(importlib.util.find_spec("torchvision"), "torchvision kurulu değil")
    def test_transform_squashes_wide_photo_instead_of_cropping(self):
        # Geniş bir görüntü: sol üçte bir kırmızı, orta yeşil, sağ mavi.
        # İndeksteki görseller sıkıştırılmış tam tablo olduğu için sorgu da sıkıştırılmalı:
        # kenarlardaki kırmızı ve mavi kaybolmamalı (Resize(256) + CenterCrop ikisini de keserdi).
        from PIL import Image

        img = np.zeros((100, 300, 3), dtype=np.uint8)
        img[:, :100, 0] = 255
        img[:, 100:200, 1] = 255
        img[:, 200:, 2] = 255
        tensor = matcher.build_transform()(Image.fromarray(img))
        self.assertEqual(tuple(tensor.shape), (3, 224, 224))
        self.assertGreater(float(tensor[0, :, 5].mean()), 1.0)    # sol kenar kırmızı
        self.assertGreater(float(tensor[2, :, -5].mean()), 1.0)   # sağ kenar mavi

    def test_classical_feature_vector_shape(self):
        img = self.rng.integers(0, 256, size=(120, 160, 3), dtype=np.uint8)
        feat = classical.extract_classical_features(img)
        self.assertEqual(feat.shape, (68,))
        self.assertEqual(feat.dtype, np.float32)
        self.assertEqual(int(np.isnan(feat).sum()), 0)


if __name__ == "__main__":
    unittest.main()