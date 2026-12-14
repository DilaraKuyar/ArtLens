"""preprocess.py testleri. Repo kökünden çalıştır:
    python -m unittest discover -s tests -t .
Gerçek fotoğraf gerekmez: tablo, perspektifle bir arka plana yerleştirilerek yapay olarak üretilir.
"""
import unittest

import cv2
import numpy as np

from src.preprocess import ALL_STEPS, detect_painting, preprocess, preprocess_stages


def make_photo(seed=0):
    """Yapay bir 'tablo fotoğrafı' ve tablonun gerçek köşeleri (sol-üst, sağ-üst, sağ-alt, sol-alt)."""
    rng = np.random.default_rng(seed)
    ph, pw = 360, 480
    y, x = np.mgrid[0:ph, 0:pw].astype(np.float32)
    painting = np.stack([90 + 120 * x / pw, 140 + 60 * np.sin(y / 60), 200 - 100 * y / ph], -1)
    painting = painting.astype(np.uint8)
    for _ in range(50):                                   # fırça darbesine benzeyen çizgiler
        c = tuple(int(v) for v in rng.integers(0, 255, 3))
        p1 = (int(rng.integers(0, pw)), int(rng.integers(0, ph)))
        p2 = (p1[0] + int(rng.integers(-80, 80)), p1[1] + int(rng.integers(-30, 30)))
        cv2.line(painting, p1, p2, c, int(rng.integers(4, 12)))

    h, w = 720, 960
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    base = 150 + 25 * np.sin(xx / 35 + 3 * np.sin(yy / 120))   # ahşap benzeri arka plan
    photo = np.stack([base * 0.85, base * 0.65, base * 0.45], -1).astype(np.uint8)

    corners = np.array([[210, 130], [700, 210], [690, 520], [200, 600]], np.float32)  # yandan bakış
    src = np.array([[0, 0], [pw - 1, 0], [pw - 1, ph - 1], [0, ph - 1]], np.float32)
    M = cv2.getPerspectiveTransform(src, corners)
    warped = cv2.warpPerspective(painting, M, (w, h))
    mask = cv2.warpPerspective(np.full((ph, pw), 255, np.uint8), M, (w, h)) > 0
    photo[mask] = warped[mask]
    noise = rng.normal(0, 4, photo.shape)
    photo = np.clip(cv2.GaussianBlur(photo, (3, 3), 0) + noise, 0, 255).astype(np.uint8)
    return photo, corners


class TestDetection(unittest.TestCase):
    def test_finds_corners_of_tilted_painting(self):
        photo, corners = make_photo()
        quad = detect_painting(photo)
        self.assertIsNotNone(quad)
        self.assertLess(np.abs(quad - corners).max(), 6.0)   # köşe hatası 6 pikselden az

    def test_no_painting_returns_none(self):
        flat = np.full((480, 640, 3), 128, np.uint8)
        self.assertIsNone(detect_painting(flat))


class TestSteps(unittest.TestCase):
    def setUp(self):
        self.photo, _ = make_photo()

    def assert_valid(self, img):
        self.assertEqual(img.dtype, np.uint8)
        self.assertEqual(img.ndim, 3)
        self.assertEqual(img.shape[2], 3)

    def test_all_steps_default(self):
        out = preprocess(self.photo)
        self.assert_valid(out)
        # perspektif düzeltilince sonuç yaklaşık tablo boyutunda olur (arka plan gider)
        self.assertLess(out.shape[0] * out.shape[1], 0.6 * self.photo.shape[0] * self.photo.shape[1])

    def test_no_steps_returns_input_unchanged(self):
        out = preprocess(self.photo, steps=[])
        self.assertTrue(np.array_equal(out, self.photo))

    def test_each_step_alone(self):
        for step in ALL_STEPS:
            with self.subTest(step=step):
                self.assert_valid(preprocess(self.photo, steps=[step]))

    def test_each_step_left_out(self):
        # ablation deneyinde kullanılacak "biri hariç hepsi" ayarları
        for step in ALL_STEPS:
            with self.subTest(without=step):
                steps = [s for s in ALL_STEPS if s != step]
                self.assert_valid(preprocess(self.photo, steps=steps))

    def test_input_not_modified(self):
        before = self.photo.copy()
        preprocess(self.photo)
        self.assertTrue(np.array_equal(before, self.photo))

    def test_unknown_step_raises(self):
        with self.assertRaises(ValueError):
            preprocess(self.photo, steps=["clahe", "white_balanse"])   # yazım hatası

    def test_string_instead_of_list_raises(self):
        with self.assertRaises(TypeError):
            preprocess(self.photo, steps="clahe")

    def test_wrong_image_format_raises(self):
        with self.assertRaises(ValueError):
            preprocess(self.photo.astype(np.float32))
        with self.assertRaises(ValueError):
            preprocess(cv2.cvtColor(self.photo, cv2.COLOR_RGB2GRAY))


class TestStages(unittest.TestCase):
    def test_stages_match_preprocess(self):
        photo, _ = make_photo()
        stages = preprocess_stages(photo)
        names = [name for name, _ in stages]
        self.assertEqual(names, ["input", "detect", "perspective", "trim", "glare", "white_balance", "clahe"])
        self.assertTrue(np.array_equal(stages[-1][1], preprocess(photo)))

    def test_stages_without_painting(self):
        flat = np.full((480, 640, 3), 128, np.uint8)
        names = [name for name, _ in preprocess_stages(flat)]
        self.assertNotIn("detect", names)          # tablo yoksa tespit/perspektif adımı görünmez
        self.assertEqual(names[0], "input")


class TestTrimBorders(unittest.TestCase):
    def test_trims_flat_bezel_without_cutting_dark_baroque_canvas(self):
        from src.preprocess import trim_borders

        rng = np.random.default_rng(7)
        # Koyu Barok tablo: tüm tuvalde hafif fırça dokusu, ortada parlak figür
        painting = np.clip(
            25.0 + rng.normal(0, 8.0, (300, 400, 3)), 0, 255
        ).astype(np.uint8)
        cv2.circle(painting, (200, 170), 90, (235, 220, 200), -1)
        cv2.rectangle(painting, (120, 110), (280, 230), (60, 40, 30), 6)

        no_border_trimmed = trim_borders(painting)
        self.assertGreaterEqual(no_border_trimmed.shape[0], 295)
        self.assertGreaterEqual(no_border_trimmed.shape[1], 395)

        bordered = cv2.copyMakeBorder(painting, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=(240, 240, 240))
        trimmed = trim_borders(bordered)
        self.assertLessEqual(abs(trimmed.shape[0] - 300), 4)
        self.assertLessEqual(abs(trimmed.shape[1] - 400), 4)

    def test_auto_select_dip_steps_distinguishes_screenshot_digital_and_camera(self):
        from src.preprocess import auto_select_dip_steps

        rng = np.random.default_rng(11)
        clean = rng.integers(10, 245, size=(300, 400, 3), dtype=np.uint8)
        steps_clean, mode_clean = auto_select_dip_steps(clean)
        self.assertEqual(mode_clean, "clean_digital")
        self.assertEqual(steps_clean, [])

        ss_white = cv2.copyMakeBorder(clean, 30, 30, 30, 60, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        steps_ss, mode_ss = auto_select_dip_steps(ss_white)
        self.assertEqual(mode_ss, "screenshot_crop_only")
        self.assertEqual(steps_ss, ["perspective", "trim"])

        photo, _ = make_photo()
        steps_photo, _ = auto_select_dip_steps(photo)
        self.assertIn("perspective", steps_photo)
        self.assertIn("white_balance", steps_photo)

        # Koyu Barok/chiaroscuro tablo (düşük siyah tabanı) CLAHE ile grileştirilmemeli
        dark_baroque = np.clip(
            18.0 + rng.normal(0, 6.0, (300, 400, 3)), 0, 255
        ).astype(np.uint8)
        cv2.circle(dark_baroque, (200, 150), 75, (185, 165, 140), -1)
        steps_dark, mode_dark = auto_select_dip_steps(dark_baroque)
        self.assertEqual(mode_dark, "clean_digital")
        self.assertNotIn("clahe", steps_dark)


if __name__ == "__main__":
    unittest.main()