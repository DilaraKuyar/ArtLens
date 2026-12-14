import unittest
from unittest.mock import patch

import cv2
import numpy as np

from src import local_match


def _make_textured_painting(seed: int, size: int = 256) -> np.ndarray:
    """SIFT/ORB icin belirgin koseler ve sekiller iceren sentetik tablo uretir."""
    rng = np.random.default_rng(seed)
    img = np.full((size, size, 3), 230, dtype=np.uint8)
    for _ in range(35):
        pt1 = tuple(int(v) for v in rng.integers(10, size - 10, size=2))
        pt2 = tuple(int(v) for v in rng.integers(10, size - 10, size=2))
        color = tuple(int(v) for v in rng.integers(0, 220, size=3))
        cv2.rectangle(img, pt1, pt2, color, thickness=int(rng.integers(1, 4)))
        center = tuple(int(v) for v in rng.integers(20, size - 20, size=2))
        cv2.circle(img, center, int(rng.integers(5, 22)), color, thickness=-1)
    return img


def _slightly_transformed(img: np.ndarray) -> np.ndarray:
    """Hafif dondurme ve parlaklik degisimi uygular (gercek cekim taklidi)."""
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), 8.0, 0.92)
    warped = cv2.warpAffine(img, M, (w, h), borderValue=(200, 200, 200))
    return np.clip(warped.astype(np.float32) * 0.9 + 10.0, 0, 255).astype(np.uint8)


class TestLocalMatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paintings = {
            10: _make_textured_painting(10),
            20: _make_textured_painting(20),
            30: _make_textured_painting(30),
        }
        cls.query_for_20 = _slightly_transformed(cls.paintings[20])

    def _loader(self, idx: int):
        return self.paintings.get(idx)

    def test_sift_and_orb_prefer_matching_painting(self):
        for method in ("sift", "orb"):
            same = local_match.match_images(self.query_for_20, self.paintings[20], method=method)
            diff = local_match.match_images(self.query_for_20, self.paintings[10], method=method)
            self.assertGreater(same["inliers"], diff["inliers"])
            self.assertGreaterEqual(same["inliers"], 10)

    def test_rerank_candidates_promotes_true_match_over_higher_cnn_score(self):
        # CNN yanlislikla 10'a daha yuksek skor vermis olsun; SIFT/ORB 20'yi one cikarmali
        cnn_candidates = [(10, 0.85), (30, 0.82), (20, 0.78), (999, 0.70)]
        cache = {}
        for method in ("sift", "orb"):
            ranked = local_match.rerank_candidates(
                self.query_for_20,
                cnn_candidates,
                image_loader=self._loader,
                method=method,
                top_k=3,
                feature_cache=cache,
            )
            self.assertEqual(len(ranked), 3)
            self.assertEqual(ranked[0]["idx"], 20)
            self.assertGreater(ranked[0]["inliers"], ranked[1]["inliers"])
        # Onbellek doldurulmus olmali
        self.assertIn(("sift", 20), cache)
        self.assertIn(("orb", 20), cache)

    def test_find_match_reranked_verified_and_rejected(self):
        cnn_candidates = [(10, 0.65), (20, 0.62), (30, 0.60)]
        with patch.object(local_match, "find_top_k", return_value=cnn_candidates):
            res = local_match.find_match_reranked(
                self.query_for_20,
                image_loader=self._loader,
                method="sift",
                cnn_top_k=50,
                min_inliers=8,
                cnn_fallback_threshold=0.75,
            )
        self.assertTrue(res["found"])
        self.assertEqual(res["idx"], 20)
        self.assertEqual(res["decision"], "sift_verified")

        blank = np.zeros((128, 128, 3), dtype=np.uint8)
        with patch.object(local_match, "find_top_k", return_value=[(10, 0.50)]):
            rejected = local_match.find_match_reranked(
                blank,
                image_loader=self._loader,
                method="sift",
                min_inliers=12,
                cnn_fallback_threshold=0.75,
            )
        self.assertFalse(rejected["found"])
        self.assertIsNone(rejected["idx"])
        self.assertEqual(rejected["decision"], "rejected_below_threshold")

    def test_invalid_method_raises_value_error(self):
        with self.assertRaises(ValueError):
            local_match.extract_local_features(self.paintings[10], method="surf")


if __name__ == "__main__":
    unittest.main()
