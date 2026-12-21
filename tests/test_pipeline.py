import json
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

import numpy as np
from fastapi.testclient import TestClient
from PIL import Image

from backend.main import app as fastapi_app
from src import metadata as metadata_module
from src import pipeline
from src.card import make_card
from src.style_model import UNSURE_MESSAGE

SAMPLE_FIXTURE = Path(__file__).resolve().parent / "fixtures" / "sample_metadata.csv"
MOCK_STYLES = [("Post_Impressionism", 0.7), ("Realism", 0.2), ("Romanticism", 0.1)]
LOW_CONF_STYLES = [("Impressionism", 0.26), ("Realism", 0.25), ("Romanticism", 0.15)]


def _make_jpeg_bytes(height: int = 40, width: int = 60, exif_orientation: int | None = None) -> bytes:
    buf = BytesIO()
    pil_img = Image.fromarray(np.full((height, width, 3), 120, dtype=np.uint8))
    if exif_orientation is not None:
        exif = pil_img.getexif()
        exif[274] = exif_orientation
        pil_img.save(buf, format="JPEG", exif=exif)
    else:
        pil_img.save(buf, format="JPEG")
    return buf.getvalue()


class TestPipeline(unittest.TestCase):
    def setUp(self):
        metadata_module.clear_metadata_cache()
        self.small_img = np.full((80, 100, 3), 100, dtype=np.uint8)

    def tearDown(self):
        metadata_module.clear_metadata_cache()

    def test_decode_valid_jpeg(self):
        decoded = pipeline.decode_image(_make_jpeg_bytes(40, 60))
        self.assertIsNotNone(decoded)
        self.assertEqual(decoded.shape, (40, 60, 3))
        self.assertEqual(decoded.dtype, np.uint8)

    def test_decode_invalid_image_bytes_returns_none(self):
        self.assertIsNone(pipeline.decode_image(b"not-an-image"))
        self.assertIsNone(pipeline.decode_image(b""))

    def test_decode_exif_orientation_correction(self):
        # Orientation 6 rotates 90 deg CW: 40x60 becomes 60x40
        oriented = pipeline.decode_image(_make_jpeg_bytes(40, 60, exif_orientation=6))
        self.assertIsNotNone(oriented)
        self.assertEqual(oriented.shape, (60, 40, 3))

    def test_resize_without_upscaling(self):
        with (
            patch.object(metadata_module, "DEFAULT_METADATA_PATH", SAMPLE_FIXTURE),
            patch.object(pipeline, "predict_style", return_value=MOCK_STYLES),
            patch.object(pipeline, "find_match", return_value=(0, 0.9)),
        ):
            proc_small, _ = pipeline.analyze(self.small_img, use_dip=False)
            self.assertEqual(proc_small.shape, (80, 100, 3))

            large_img = np.zeros((2000, 3200, 3), dtype=np.uint8)
            proc_large, _ = pipeline.analyze(large_img, use_dip=False)
            self.assertEqual(proc_large.shape, (1000, 1600, 3))

    def test_dip_enabled_and_disabled(self):
        with (
            patch.object(metadata_module, "DEFAULT_METADATA_PATH", SAMPLE_FIXTURE),
            patch.object(pipeline, "predict_style", return_value=MOCK_STYLES),
            patch.object(pipeline, "find_match", return_value=(0, 0.9)),
            patch.object(pipeline, "preprocess", wraps=pipeline.preprocess) as mock_pre,
        ):
            pipeline.analyze(self.small_img, use_dip=True)
            self.assertEqual(mock_pre.call_count, 1)
            pipeline.analyze(self.small_img, use_dip=False)
            self.assertEqual(mock_pre.call_count, 1)

    def test_dip_on_by_default_and_custom_steps_forwarded(self):
        with (
            patch.object(metadata_module, "DEFAULT_METADATA_PATH", SAMPLE_FIXTURE),
            patch.object(pipeline, "predict_style", return_value=MOCK_STYLES),
            patch.object(pipeline, "find_match", return_value=(0, 0.9)),
            patch.object(pipeline, "preprocess", wraps=pipeline.preprocess) as mock_pre,
        ):
            pipeline.analyze(self.small_img)
            self.assertEqual(mock_pre.call_count, 1)

            pipeline.analyze(self.small_img, use_dip=True, dip_steps=["white_balance", "clahe"])
            self.assertEqual(mock_pre.call_count, 2)
            self.assertEqual(mock_pre.call_args.kwargs.get("steps"), ["white_balance", "clahe"])

    def test_result_structure_and_json_serialization(self):
        with (
            patch.object(metadata_module, "DEFAULT_METADATA_PATH", SAMPLE_FIXTURE),
            patch.object(pipeline, "predict_style", return_value=MOCK_STYLES),
            patch.object(pipeline, "find_match", return_value=(np.int64(0), np.float32(0.92))),
        ):
            _, result = pipeline.analyze(self.small_img, use_dip=False)

        self.assertEqual(set(result.keys()), {"styles", "style_confident", "match"})
        self.assertTrue(result["style_confident"])
        self.assertEqual(
            set(result["match"].keys()),
            {"found", "id", "title", "artist", "style", "genre", "year", "similarity"},
        )
        self.assertIs(type(result["match"]["id"]), int)
        self.assertIs(type(result["match"]["similarity"]), float)
        serialized = json.dumps(result)
        self.assertIn("The Starry Night", serialized)

    def test_similarity_threshold_above_equal_below(self):
        with (
            patch.object(metadata_module, "DEFAULT_METADATA_PATH", SAMPLE_FIXTURE),
            patch.object(pipeline, "predict_style", return_value=MOCK_STYLES),
        ):
            with patch.object(pipeline, "find_match", return_value=(0, 0.90)):
                _, res_above = pipeline.analyze(self.small_img, use_dip=False)
            self.assertTrue(res_above["match"]["found"])

            with patch.object(pipeline, "find_match", return_value=(0, 0.80)):
                _, res_equal = pipeline.analyze(self.small_img, use_dip=False)
            self.assertTrue(res_equal["match"]["found"])

            with patch.object(pipeline, "find_match", return_value=(0, 0.79)):
                _, res_below = pipeline.analyze(self.small_img, use_dip=False)
            self.assertFalse(res_below["match"]["found"])
            self.assertEqual(len(res_below["styles"]), 3)

    def test_none_index_unknown_id_and_missing_metadata(self):
        with (
            patch.object(metadata_module, "DEFAULT_METADATA_PATH", SAMPLE_FIXTURE),
            patch.object(pipeline, "predict_style", return_value=MOCK_STYLES),
        ):
            with patch.object(pipeline, "find_match", return_value=(None, None)):
                _, res_none = pipeline.analyze(self.small_img, use_dip=False)
            self.assertFalse(res_none["match"]["found"])
            self.assertEqual(len(res_none["styles"]), 3)

            with patch.object(pipeline, "find_match", return_value=(999, 0.95)):
                _, res_unknown = pipeline.analyze(self.small_img, use_dip=False)
            self.assertFalse(res_unknown["match"]["found"])
            self.assertEqual(len(res_unknown["styles"]), 3)

        missing_path = Path(tempfile.gettempdir()) / "nonexistent_test_metadata.csv"
        with (
            patch.object(metadata_module, "DEFAULT_METADATA_PATH", missing_path),
            patch.object(pipeline, "predict_style", return_value=MOCK_STYLES),
            patch.object(pipeline, "find_match", return_value=(0, 0.95)),
        ):
            _, res_missing = pipeline.analyze(self.small_img, use_dip=False)
        self.assertFalse(res_missing["match"]["found"])
        self.assertEqual(len(res_missing["styles"]), 3)
        self.assertIn("metadata_error", res_missing)
        json.dumps(res_missing)

    def test_low_confidence_style_sets_warning_and_preserves_predictions(self):
        with (
            patch.object(metadata_module, "DEFAULT_METADATA_PATH", SAMPLE_FIXTURE),
            patch.object(pipeline, "predict_style", return_value=LOW_CONF_STYLES),
            patch.object(pipeline, "find_match", return_value=(0, 0.90)),
        ):
            _, result = pipeline.analyze(self.small_img, use_dip=False)

        self.assertFalse(result["style_confident"])
        self.assertEqual(result["style_warning"], UNSURE_MESSAGE)
        self.assertEqual(len(result["styles"]), 3)
        self.assertEqual(result["styles"][0]["name"], "Impressionism")

    def test_missing_style_model_handles_gracefully_without_fabricating(self):
        with (
            patch.object(
                pipeline,
                "predict_style",
                side_effect=FileNotFoundError("style_resnet50.pt not found"),
            ),
            patch.object(pipeline, "find_match", return_value=(None, None)),
        ):
            _, result = pipeline.analyze(self.small_img, use_dip=False)

        self.assertEqual(result["styles"], [])
        self.assertFalse(result["style_confident"])
        self.assertIn("style_error", result)
        self.assertIn("style_resnet50.pt", result["style_error"])

    def test_missing_matching_index_preserves_styles_and_sets_match_error(self):
        with (
            patch.object(pipeline, "predict_style", return_value=MOCK_STYLES),
            patch.object(
                pipeline,
                "find_match",
                side_effect=FileNotFoundError("features.npy not found"),
            ),
        ):
            _, result = pipeline.analyze(self.small_img, use_dip=False)

        self.assertEqual(len(result["styles"]), 3)
        self.assertTrue(result["style_confident"])
        self.assertFalse(result["match"]["found"])
        self.assertIn("match_error", result)
        self.assertIn("features.npy", result["match_error"])

    def test_corrupt_matching_index_value_error_handled_gracefully(self):
        with (
            patch.object(pipeline, "predict_style", return_value=MOCK_STYLES),
            patch.object(
                pipeline,
                "find_match",
                side_effect=ValueError("feature_ids length mismatch"),
            ),
        ):
            _, result = pipeline.analyze(self.small_img, use_dip=False)

        self.assertEqual(len(result["styles"]), 3)
        self.assertFalse(result["match"]["found"])
        self.assertIn("match_error", result)
        self.assertIn("feature_ids", result["match_error"])

    def test_sift_reranking_runs_automatically_when_reference_images_exist(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            img_dir = Path(tmpdir)
            Image.fromarray(self.small_img).save(img_dir / "0.jpg")
            sift_result = {
                "found": True,
                "idx": 0,
                "cnn_score": 0.72,
                "inliers": 45,
                "good_matches": 60,
                "decision": "sift_verified",
            }
            with (
                patch.object(metadata_module, "DEFAULT_METADATA_PATH", SAMPLE_FIXTURE),
                patch.object(pipeline, "DEFAULT_IMAGES_DIR", img_dir),
                patch.object(pipeline, "predict_style", return_value=MOCK_STYLES),
                patch.object(pipeline, "find_match_reranked", return_value=sift_result) as mock_sift,
            ):
                _, res = pipeline.analyze(self.small_img, use_dip=False, use_sift=True)

            self.assertEqual(mock_sift.call_count, 1)
            self.assertTrue(res["match"]["found"])
            self.assertEqual(res["match"]["title"], "The Starry Night")
            self.assertAlmostEqual(res["match"]["similarity"], 0.72, places=4)


class TestCard(unittest.TestCase):
    def setUp(self):
        metadata_module.clear_metadata_cache()

    def tearDown(self):
        metadata_module.clear_metadata_cache()

    def test_card_with_missing_date_and_similarity_and_underscores(self):
        with patch.object(metadata_module, "DEFAULT_METADATA_PATH", SAMPLE_FIXTURE):
            html_out = make_card(4, MOCK_STYLES, similarity=0.88)

        self.assertIn("The Great Wave off Kanagawa", html_out)
        self.assertIn("88% match", html_out)
        self.assertIn("Post Impressionism", html_out)
        self.assertNotIn("Date</span>", html_out)

    def test_card_with_none_index_and_html_escaping(self):
        html_out = make_card(None, [("<script>alert(1)</script>", 0.5)], similarity=None)
        self.assertIn("Not found in the dataset", html_out)
        self.assertNotIn("<script>", html_out)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html_out)

    def test_card_displays_low_confidence_warning_above_predictions(self):
        html_out = make_card(None, LOW_CONF_STYLES, similarity=None)
        warning_pos = html_out.find(UNSURE_MESSAGE)
        pred_pos = html_out.find("Impressionism")
        self.assertNotEqual(warning_pos, -1)
        self.assertNotEqual(pred_pos, -1)
        self.assertLess(warning_pos, pred_pos)

    def test_card_distinguishes_unavailable_matching_from_no_match(self):
        html_out = make_card(
            None,
            MOCK_STYLES,
            similarity=None,
            match_error="features.npy not found",
        )
        self.assertIn("Artwork Matching Unavailable", html_out)
        self.assertIn("features.npy not found", html_out)
        self.assertNotIn("Not found in the dataset", html_out)


class TestFastAPI(unittest.TestCase):
    def setUp(self):
        metadata_module.clear_metadata_cache()
        self.client = TestClient(fastapi_app)

    def tearDown(self):
        metadata_module.clear_metadata_cache()

    def test_health_endpoint(self):
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json(), {"status": "ok"})

    def test_analyze_valid_image_returns_200(self):
        with (
            patch.object(metadata_module, "DEFAULT_METADATA_PATH", SAMPLE_FIXTURE),
            patch.object(pipeline, "predict_style", return_value=MOCK_STYLES),
            patch.object(pipeline, "find_match", return_value=(0, 0.95)),
        ):
            resp = self.client.post(
                "/api/analyze",
                files={"file": ("artwork.jpg", _make_jpeg_bytes(40, 60), "image/jpeg")},
            )
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(set(body.keys()), {"styles", "style_confident", "match"})
        self.assertTrue(body["match"]["found"])
        self.assertEqual(body["match"]["title"], "The Starry Night")

    def test_analyze_invalid_image_returns_400(self):
        resp = self.client.post(
            "/api/analyze",
            files={"file": ("bad.jpg", b"invalid-bytes", "image/jpeg")},
        )
        self.assertEqual(resp.status_code, 400)

    def test_analyze_missing_style_model_returns_503(self):
        with (
            patch.object(
                pipeline,
                "predict_style",
                side_effect=FileNotFoundError("style_resnet50.pt not found"),
            ),
            patch.object(pipeline, "find_match", return_value=(None, None)),
        ):
            resp = self.client.post(
                "/api/analyze",
                files={"file": ("artwork.jpg", _make_jpeg_bytes(40, 60), "image/jpeg")},
            )
        self.assertEqual(resp.status_code, 503)
        self.assertIn("style_resnet50.pt", resp.json()["detail"])

    def test_analyze_dip_mode_default_preserves_full_dip(self):
        captured: list[tuple[bool, bool]] = []
        mock_result = {
            "styles": [{"name": "Post_Impressionism", "confidence": 0.7}],
            "style_confident": True,
            "match": {
                "found": False,
                "id": None,
                "title": None,
                "artist": None,
                "style": None,
                "genre": None,
                "year": None,
                "similarity": None,
            },
        }

        def fake_analyze(img, use_dip=True, auto_dip=False):
            captured.append((use_dip, auto_dip))
            return img, mock_result

        with patch("backend.main.analyze", side_effect=fake_analyze):
            resp = self.client.post(
                "/api/analyze",
                files={"file": ("artwork.jpg", _make_jpeg_bytes(40, 60), "image/jpeg")},
            )

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(captured, [(True, False)])

    def test_analyze_dip_mode_auto_full_off(self):
        mock_result = {
            "styles": [{"name": "Post_Impressionism", "confidence": 0.7}],
            "style_confident": True,
            "match": {
                "found": False,
                "id": None,
                "title": None,
                "artist": None,
                "style": None,
                "genre": None,
                "year": None,
                "similarity": None,
            },
        }

        expected = {
            "auto": (True, True),
            "full": (True, False),
            "off": (False, False),
        }
        for mode, expected_flags in expected.items():
            captured: list[tuple[bool, bool]] = []

            def fake_analyze(img, use_dip=True, auto_dip=False):
                captured.append((use_dip, auto_dip))
                return img, mock_result

            with patch("backend.main.analyze", side_effect=fake_analyze):
                resp = self.client.post(
                    "/api/analyze",
                    files={"file": ("artwork.jpg", _make_jpeg_bytes(40, 60), "image/jpeg")},
                    data={"dip_mode": mode},
                )

            self.assertEqual(resp.status_code, 200)
            self.assertEqual(captured, [expected_flags])

    def test_analyze_invalid_dip_mode_returns_400(self):
        resp = self.client.post(
            "/api/analyze",
            files={"file": ("artwork.jpg", _make_jpeg_bytes(40, 60), "image/jpeg")},
            data={"dip_mode": "invalid"},
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("dip_mode", resp.json()["detail"])

    def test_analyze_without_include_processed_image_omits_preview(self):
        mock_result = {
            "styles": [{"name": "Post_Impressionism", "confidence": 0.7}],
            "style_confident": True,
            "match": {
                "found": False,
                "id": None,
                "title": None,
                "artist": None,
                "style": None,
                "genre": None,
                "year": None,
                "similarity": None,
            },
        }
        with patch("backend.main.analyze", side_effect=lambda img, **kw: (img, mock_result)):
            resp = self.client.post(
                "/api/analyze",
                files={"file": ("artwork.jpg", _make_jpeg_bytes(40, 60), "image/jpeg")},
            )
        self.assertEqual(resp.status_code, 200)
        self.assertNotIn("processed_image", resp.json())

    def test_analyze_with_include_processed_image_returns_valid_jpeg_preview(self):
        import base64

        mock_result = {
            "styles": [{"name": "Post_Impressionism", "confidence": 0.7}],
            "style_confident": True,
            "match": {
                "found": False,
                "id": None,
                "title": None,
                "artist": None,
                "style": None,
                "genre": None,
                "year": None,
                "similarity": None,
            },
        }
        with patch("backend.main.analyze", side_effect=lambda img, **kw: (img, mock_result)):
            resp = self.client.post(
                "/api/analyze",
                files={"file": ("artwork.jpg", _make_jpeg_bytes(40, 60), "image/jpeg")},
                data={"dip_mode": "auto", "include_processed_image": "true"},
            )
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertIn("processed_image", body)
        preview = body["processed_image"]
        self.assertEqual(preview["mime_type"], "image/jpeg")
        self.assertEqual(preview["width"], 60)
        self.assertEqual(preview["height"], 40)
        decoded = Image.open(BytesIO(base64.b64decode(preview["base64"])))
        self.assertEqual(decoded.format, "JPEG")
        self.assertEqual(decoded.size, (60, 40))

    def test_analyze_include_processed_image_with_all_dip_modes(self):
        mock_result = {
            "styles": [{"name": "Post_Impressionism", "confidence": 0.7}],
            "style_confident": True,
            "match": {
                "found": False,
                "id": None,
                "title": None,
                "artist": None,
                "style": None,
                "genre": None,
                "year": None,
                "similarity": None,
            },
        }
        for mode in ("auto", "full", "off"):
            with patch("backend.main.analyze", side_effect=lambda img, **kw: (img, mock_result)):
                resp = self.client.post(
                    "/api/analyze",
                    files={"file": ("artwork.jpg", _make_jpeg_bytes(40, 60), "image/jpeg")},
                    data={"dip_mode": mode, "include_processed_image": "true"},
                )
            self.assertEqual(resp.status_code, 200)
            self.assertIn("processed_image", resp.json())

    def test_analyze_preview_encoding_failure_preserves_analysis_result(self):
        mock_result = {
            "styles": [{"name": "Post_Impressionism", "confidence": 0.7}],
            "style_confident": True,
            "match": {
                "found": False,
                "id": None,
                "title": None,
                "artist": None,
                "style": None,
                "genre": None,
                "year": None,
                "similarity": None,
            },
        }
        with (
            patch("backend.main.analyze", side_effect=lambda img, **kw: (img, mock_result)),
            patch("backend.main._encode_processed_preview", return_value=None),
        ):
            resp = self.client.post(
                "/api/analyze",
                files={"file": ("artwork.jpg", _make_jpeg_bytes(40, 60), "image/jpeg")},
                data={"include_processed_image": "true"},
            )
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body["styles"][0]["name"], "Post_Impressionism")
        self.assertNotIn("processed_image", body)


if __name__ == "__main__":
    unittest.main()


def test_corrupt_style_model_reported_not_crashed(tmp_path, monkeypatch):
    """Bozuk model dosyası sunumda isteği çökertmemeli, uyarı olarak dönmeli."""
    from src import style_model as sm

    (tmp_path / "clip_vitl14").mkdir()
    (tmp_path / "style_clip_head.pt").write_bytes(b"bozuk")
    monkeypatch.setattr(sm, "MODEL_DIR", tmp_path)
    monkeypatch.setattr(sm, "_state", None)
    monkeypatch.setattr(metadata_module, "DEFAULT_METADATA_PATH", SAMPLE_FIXTURE)
    monkeypatch.setattr(pipeline, "find_match", lambda img: (0, 0.9))
    _, result = pipeline.analyze(np.zeros((60, 80, 3), np.uint8))
    assert result["styles"] == [] and "style_clip_head.pt" in result["style_error"]
