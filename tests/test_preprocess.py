"""preprocess.py testleri. Repo kökünden çalıştır:
    python -m pytest -q tests/test_preprocess.py
Gerçek fotoğraf gerekmez: sahneler (A4 kâğıt, çerçeve, oval tablo, ekran görüntüsü) yapay üretilir.
"""
import unittest

import cv2
import numpy as np

from src.preprocess import (
    ALL_STEPS,
    auto_select_dip_steps,
    classify_source,
    detect_painting,
    ellipse_display,
    find_painting,
    match_steps,
    paper_white,
    preprocess,
    preprocess_stages,
    trim_borders,
)


def make_painting(h=360, w=480, seed=0):
    """Fırça darbesine benzeyen çizgilerle dolu, dokulu yapay bir tablo."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    painting = np.stack([90 + 120 * x / w, 140 + 60 * np.sin(y / 60), 200 - 100 * y / h], -1).astype(np.uint8)
    for _ in range(60):
        c = tuple(int(v) for v in rng.integers(0, 255, 3))
        p1 = (int(rng.integers(0, w)), int(rng.integers(0, h)))
        p2 = (p1[0] + int(rng.integers(-80, 80)), p1[1] + int(rng.integers(-30, 30)))
        cv2.line(painting, p1, p2, c, int(rng.integers(4, 12)))
    return painting


def wood(h, w):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    base = 150 + 25 * np.sin(xx / 35 + 3 * np.sin(yy / 120))
    return np.stack([base * 0.85, base * 0.65, base * 0.45], -1).astype(np.uint8)


def place(photo, img, corners, mask=None):
    """img'i perspektifle photo üzerine corners köşelerine yerleştirir."""
    h, w = img.shape[:2]
    src = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
    M = cv2.getPerspectiveTransform(src, np.float32(corners))
    warped = cv2.warpPerspective(img, M, (photo.shape[1], photo.shape[0]))
    m = np.full((h, w), 255, np.uint8) if mask is None else mask
    region = cv2.warpPerspective(m, M, (photo.shape[1], photo.shape[0])) > 127
    photo[region] = warped[region]
    return M


def camera_noise(photo, seed=0):
    rng = np.random.default_rng(seed)
    return np.clip(cv2.GaussianBlur(photo, (3, 3), 0) + rng.normal(0, 4, photo.shape), 0, 255).astype(np.uint8)


def make_photo(seed=0):
    """Ahşap masada yandan çekilmiş tablo. Döner: (foto, gerçek köşeler)."""
    photo = wood(720, 960)
    corners = np.float32([[210, 130], [700, 210], [690, 520], [200, 600]])
    place(photo, make_painting(seed=seed), corners)
    return camera_noise(photo, seed), corners


def make_a4_photo(seed=0):
    """Duvara asılmış dikey A4 kâğıdın içinde yatay tablo. Döner: (foto, tablonun köşeleri)."""
    photo = np.full((1000, 750, 3), 225, np.uint8)
    photo[:] = np.clip(photo + np.linspace(-15, 15, 750)[None, :, None], 0, 255).astype(np.uint8)  # ışık eğimi
    paper = np.full((1188, 840, 3), 248, np.uint8)                   # A4 oranı
    painting = make_painting(seed=seed)
    paper[400:400 + 360, 180:180 + 480] = painting
    paper_corners = np.float32([[120, 90], [640, 120], [630, 860], [110, 840]])
    M = place(photo, paper, paper_corners)
    inner = np.float32([[[180, 400], [659, 400], [659, 759], [180, 759]]])
    return camera_noise(photo, seed), cv2.perspectiveTransform(inner, M)[0]


def make_a4_print_with_margin_photo(seed=0):
    """A4 kâğıda basılı, kendi krem kenar boşluğu olan bir görsel (ör. taranmış gravür).
    Döner: (foto, krem payı dahil görselin köşeleri)."""
    photo = np.full((1000, 750, 3), 225, np.uint8)
    paper = np.full((1188, 840, 3), 248, np.uint8)
    scan = np.full((460, 380, 3), (222, 214, 200), np.uint8)          # krem kenar boşluğu
    scan[30:400, 30:350] = make_painting(370, 320, seed) // 3          # koyu gravür
    paper[300:760, 230:610] = scan
    M = place(photo, paper, np.float32([[120, 90], [640, 120], [630, 860], [110, 840]]))
    outer = np.float32([[[230, 300], [609, 300], [609, 759], [230, 759]]])
    return camera_noise(photo, seed), cv2.perspectiveTransform(outer, M)[0]


def make_oval_photo(seed=0):
    """A4 kâğıda basılmış oval tablo. Döner: (foto, elips merkezi, eksenler)."""
    photo = np.full((900, 700, 3), 210, np.uint8)
    paper = np.full((900, 640, 3), 248, np.uint8)
    painting = make_painting(400, 300, seed)
    mask = np.zeros((400, 300), np.uint8)
    cv2.ellipse(mask, (150, 200), (149, 199), 0, 0, 360, 255, -1)
    roi = paper[250:650, 170:470]
    roi[mask > 0] = painting[mask > 0]
    photo[0:900, 30:670] = paper
    photo = cv2.copyMakeBorder(photo, 60, 60, 60, 60, cv2.BORDER_CONSTANT, value=(205, 200, 190))
    return camera_noise(photo, seed), (60 + 30 + 170 + 150, 60 + 250 + 200), (300, 400)


def corner_error(a, b):
    return float(np.abs(np.float32(a) - np.float32(b)).max())


class TestDetection(unittest.TestCase):
    def test_finds_corners_of_tilted_painting(self):
        photo, corners = make_photo()
        quad = detect_painting(photo)
        self.assertIsNotNone(quad)
        self.assertLess(corner_error(quad, corners), 6.0)

    def test_finds_painting_inside_a4_not_the_paper(self):
        # Eski sürümün en büyük hatası: kâğıdın kenarını bulup beyaz kâğıdı tabloya katmak.
        photo, corners = make_a4_photo()
        det = find_painting(photo)
        self.assertIsNotNone(det)
        self.assertEqual(det["kind"], "quad")
        self.assertLess(corner_error(det["quad"], corners), 8.0)

    def test_keeps_printed_cream_margin(self):
        # Kâğıda basılı görselin krem kenar boşluğu dijital görselin parçasıdır, kesilmemeli.
        photo, corners = make_a4_print_with_margin_photo()
        det = find_painting(photo)
        self.assertIsNotNone(det)
        self.assertLess(corner_error(det["quad"], corners), 10.0)

    def test_finds_oval_painting_as_ellipse(self):
        photo, center, axes = make_oval_photo()
        det = find_painting(photo)
        self.assertIsNotNone(det)
        self.assertEqual(det["kind"], "ellipse")
        (cx, cy), (a, b), _ = det["ellipse"]
        self.assertLess(np.hypot(cx - center[0], cy - center[1]), 6.0)
        self.assertLess(abs(min(a, b) - min(axes)), 10.0)
        self.assertLess(abs(max(a, b) - max(axes)), 10.0)

    def test_no_painting_returns_none(self):
        flat = np.full((480, 640, 3), 128, np.uint8)
        self.assertIsNone(detect_painting(flat))
        self.assertIsNone(find_painting(flat))

    def test_object_inside_painting_is_not_cropped(self):
        # Kareyi dolduran tablonun içindeki düz renkli dikdörtgen, tablo sanılmamalı.
        painting = make_painting(600, 800, seed=3)
        cv2.rectangle(painting, (450, 80), (650, 300), (230, 90, 40), -1)
        self.assertIsNone(find_painting(painting))


class TestSource(unittest.TestCase):
    def test_clean_digital_image_is_untouched(self):
        clean = make_painting(seed=5)
        steps, mode = auto_select_dip_steps(clean)
        self.assertEqual((steps, mode), ([], "digital"))
        self.assertTrue(np.array_equal(preprocess(clean, steps=steps), clean))

    def test_screenshot_margin_is_cropped_without_changing_pixels(self):
        painting = make_painting(seed=6)
        shot = cv2.copyMakeBorder(painting, 40, 60, 90, 70, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        steps, mode = auto_select_dip_steps(shot)
        self.assertEqual(mode, "digital_margin")
        out = preprocess(shot, steps=steps)
        self.assertLessEqual(abs(out.shape[0] - painting.shape[0]), 2)
        self.assertLessEqual(abs(out.shape[1] - painting.shape[1]), 2)
        # yeniden örnekleme yok: çıktı, ekran görüntüsünün birebir bir parçası
        res = cv2.matchTemplate(shot, out, cv2.TM_SQDIFF)
        y, x = np.unravel_index(np.argmin(res), res.shape)
        self.assertTrue(np.array_equal(out, shot[y:y + out.shape[0], x:x + out.shape[1]]))

    def test_camera_photo_is_cropped(self):
        photo, _ = make_a4_photo()
        self.assertEqual(classify_source(photo), "camera")
        steps, mode = auto_select_dip_steps(photo)
        self.assertEqual(mode, "camera")
        self.assertIn("perspective", steps)
        self.assertNotIn("white_balance", steps)       # griye çeken renk adımları otomatik modda kapalı
        self.assertNotIn("clahe", steps)
        self.assertNotIn("paper_white", match_steps(steps))   # eşleştirme renk düzeltmesiz kırpımla
        out = preprocess(photo, steps=steps)
        self.assertLess(out.shape[0] * out.shape[1], 0.35 * photo.shape[0] * photo.shape[1])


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
        self.assertLess(out.shape[0] * out.shape[1], 0.6 * self.photo.shape[0] * self.photo.shape[1])

    def test_no_steps_returns_input_unchanged(self):
        self.assertTrue(np.array_equal(preprocess(self.photo, steps=[]), self.photo))

    def test_each_step_alone(self):
        for step in ALL_STEPS:
            with self.subTest(step=step):
                self.assert_valid(preprocess(self.photo, steps=[step]))

    def test_each_step_left_out(self):
        for step in ALL_STEPS:
            with self.subTest(without=step):
                self.assert_valid(preprocess(self.photo, steps=[s for s in ALL_STEPS if s != step]))

    def test_input_not_modified(self):
        before = self.photo.copy()
        preprocess(self.photo)
        self.assertTrue(np.array_equal(before, self.photo))

    def test_oval_output_is_white_outside_ellipse(self):
        photo, _, _ = make_oval_photo()
        out = preprocess(photo, steps=["perspective"])
        self.assertTrue((out[0, 0] >= 250).all() and (out[-1, -1] >= 250).all())
        shown = ellipse_display(out)                       # yalnızca arayüz için siyah köşe
        self.assertTrue((shown[0, 0] == 0).all() and (shown[-1, -1] == 0).all())
        c = (out.shape[0] // 2, out.shape[1] // 2)
        self.assertTrue(np.array_equal(shown[c], out[c]))   # tablonun kendisi değişmez

    def test_unknown_step_raises(self):
        with self.assertRaises(ValueError):
            preprocess(self.photo, steps=["clahe", "white_balanse"])

    def test_string_instead_of_list_raises(self):
        with self.assertRaises(TypeError):
            preprocess(self.photo, steps="clahe")

    def test_wrong_image_format_raises(self):
        with self.assertRaises(ValueError):
            preprocess(self.photo.astype(np.float32))
        with self.assertRaises(ValueError):
            preprocess(cv2.cvtColor(self.photo, cv2.COLOR_RGB2GRAY))


class TestPaperWhite(unittest.TestCase):
    def test_grey_paper_becomes_white(self):
        photo, corners = make_a4_photo()
        dim = (photo.astype(np.float32) * np.float32([0.75, 0.72, 0.62])).astype(np.uint8)   # loş, sarı ışık
        det = find_painting(dim)
        out = paper_white(dim, det)
        paper = out[150:250, 200:550].reshape(-1, 3).astype(np.float32).mean(0)          # kâğıdın üst payı
        self.assertTrue((paper > 235).all() and np.ptp(paper) < 12)

    def test_no_change_without_paper(self):
        photo, _ = make_photo()                       # ahşap masa: renkli zemin, kâğıt yok
        det = find_painting(photo)
        self.assertTrue(np.array_equal(paper_white(photo, det), photo))


class TestStages(unittest.TestCase):
    def test_stages_match_preprocess(self):
        photo, _ = make_a4_photo()
        stages = preprocess_stages(photo)
        names = [name for name, _ in stages]
        self.assertEqual(names, ["input", "detect", "paper_white", "perspective", "trim", "glare", "white_balance", "clahe"])
        self.assertTrue(np.array_equal(stages[-1][1], preprocess(photo)))

    def test_stages_without_painting(self):
        flat = np.full((480, 640, 3), 128, np.uint8)
        names = [name for name, _ in preprocess_stages(flat)]
        self.assertNotIn("detect", names)
        self.assertEqual(names[0], "input")


class TestTrimBorders(unittest.TestCase):
    def test_trims_flat_bezel_without_cutting_dark_baroque_canvas(self):
        rng = np.random.default_rng(7)
        painting = np.clip(25.0 + rng.normal(0, 8.0, (300, 400, 3)), 0, 255).astype(np.uint8)
        cv2.circle(painting, (200, 170), 90, (235, 220, 200), -1)
        cv2.rectangle(painting, (120, 110), (280, 230), (60, 40, 30), 6)
        no_border = trim_borders(painting)
        self.assertGreaterEqual(no_border.shape[0], 295)
        self.assertGreaterEqual(no_border.shape[1], 395)
        bordered = cv2.copyMakeBorder(painting, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=(240, 240, 240))
        trimmed = trim_borders(bordered)
        self.assertLessEqual(abs(trimmed.shape[0] - 300), 4)
        self.assertLessEqual(abs(trimmed.shape[1] - 400), 4)


if __name__ == "__main__":
    unittest.main()
