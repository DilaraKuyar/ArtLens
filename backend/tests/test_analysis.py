import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend.src import analysis, metadata


class TestAnalysisPipeline(unittest.TestCase):
    def test_successful_artwork_match(self):
        with patch.dict(os.environ, {"ARTLENS_MOCK_MATCH_MODE": "found"}):
            result = analysis.analyze_artwork(b"fake-image", "artwork.jpg")

        self.assertEqual(result["filename"], "artwork.jpg")
        self.assertTrue(result["mock"])
        self.assertTrue(result["match"]["found"])
        self.assertEqual(result["match"]["id"], 0)
        self.assertEqual(result["match"]["title"], "The Starry Night")
        self.assertEqual(result["match"]["artist"], "Vincent van Gogh")
        self.assertEqual(result["match"]["style"], "Post-Impressionism")
        self.assertEqual(result["match"]["genre"], "landscape")
        self.assertEqual(result["match"]["year"], "1889")
        self.assertEqual(result["match"]["similarity"], 0.95)

    def test_no_artwork_match_preserves_predictions(self):
        with patch.dict(os.environ, {"ARTLENS_MOCK_MATCH_MODE": "not_found"}):
            result = analysis.analyze_artwork(b"fake-image", "artwork.jpg")

        self.assertTrue(result["mock"])
        self.assertFalse(result["match"]["found"])
        self.assertIsNone(result["match"]["id"])
        self.assertIsNone(result["match"]["title"])
        self.assertIsNone(result["match"]["artist"])
        self.assertIsNone(result["match"]["style"])
        self.assertIsNone(result["match"]["genre"])
        self.assertIsNone(result["match"]["year"])
        self.assertIsNone(result["match"]["similarity"])
        self.assertGreater(len(result["styles"]), 0)
        self.assertGreater(len(result["artists"]), 0)

    def test_unknown_artwork_id_returns_not_found(self):
        with patch.object(analysis, "find_match", return_value=(999, 0.5)):
            result = analysis.analyze_artwork(b"fake-image", "unknown.jpg")

        self.assertFalse(result["match"]["found"])
        self.assertIsNone(result["match"]["title"])
        self.assertGreater(len(result["styles"]), 0)
        self.assertGreater(len(result["artists"]), 0)

    def test_missing_metadata_fields_handled_gracefully(self):
        with patch.dict(os.environ, {"ARTLENS_MOCK_MATCH_MODE": "missing_year"}):
            result = analysis.analyze_artwork(b"fake-image", "wave.jpg")

        self.assertTrue(result["match"]["found"])
        self.assertEqual(result["match"]["id"], 4)
        self.assertEqual(result["match"]["title"], "The Great Wave off Kanagawa")
        self.assertIsNone(result["match"]["year"])
        self.assertEqual(result["match"]["similarity"], 0.88)

    def test_response_structure_and_mock_flag(self):
        with patch.dict(os.environ, {"ARTLENS_MOCK_MATCH_MODE": "found"}):
            result = analysis.analyze_artwork(b"fake-image", "sample.jpg")

        self.assertEqual(
            set(result.keys()),
            {"filename", "mock", "styles", "artists", "match"},
        )
        self.assertEqual(
            set(result["match"].keys()),
            {"found", "id", "title", "artist", "style", "genre", "year", "similarity"},
        )
        self.assertIs(result["mock"], True)

    def test_pipeline_execution_order(self):
        call_order: list[str] = []

        def fake_preprocess(img, steps=None):
            call_order.append("preprocess")
            return img

        def fake_predict_style(img):
            call_order.append("predict_style")
            return [{"name": "Post-Impressionism", "confidence": 0.92}]

        def fake_predict_artist(img):
            call_order.append("predict_artist")
            return [{"name": "Vincent van Gogh", "confidence": 0.86}]

        def fake_find_match(img):
            call_order.append("find_match")
            return (0, 0.95)

        with (
            patch.object(analysis, "preprocess", side_effect=fake_preprocess),
            patch.object(analysis, "predict_style", side_effect=fake_predict_style),
            patch.object(analysis, "predict_artist", side_effect=fake_predict_artist),
            patch.object(analysis, "find_match", side_effect=fake_find_match),
        ):
            analysis.analyze_artwork(b"fake-image", "artwork.jpg")

        self.assertEqual(
            call_order,
            ["preprocess", "predict_style", "predict_artist", "find_match"],
        )

    def test_real_metadata_test_mode_uses_real_source(self):
        real_fixture = (
            "idx,title,artist,date,genre,style\n"
            "0,Cornelia Street,John French Sloan,1920,cityscape,New Realism\n"
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            real_csv = Path(tmpdir) / "metadata.csv"
            real_csv.write_text(real_fixture, encoding="utf-8")

            with (
                patch.dict(os.environ, {"ARTLENS_MOCK_MATCH_MODE": "real_metadata_test"}),
                patch.object(metadata, "REAL_METADATA_PATH", real_csv),
            ):
                result = analysis.analyze_artwork(b"fake-image", "artwork.jpg")

        self.assertTrue(result["mock"])
        self.assertTrue(result["match"]["found"])
        self.assertEqual(result["match"]["id"], 0)
        self.assertEqual(result["match"]["title"], "Cornelia Street")
        self.assertEqual(result["match"]["artist"], "John French Sloan")
        self.assertEqual(result["match"]["year"], "1920")
        self.assertEqual(result["match"]["genre"], "cityscape")
        self.assertEqual(result["match"]["style"], "New Realism")
        self.assertEqual(result["match"]["similarity"], 0.95)

    def test_real_metadata_test_mode_missing_file_raises_clear_error(self):
        missing_path = Path(tempfile.gettempdir()) / "nonexistent_real_metadata.csv"
        with (
            patch.dict(os.environ, {"ARTLENS_MOCK_MATCH_MODE": "real_metadata_test"}),
            patch.object(metadata, "REAL_METADATA_PATH", missing_path),
        ):
            with self.assertRaises(FileNotFoundError):
                analysis.analyze_artwork(b"fake-image", "artwork.jpg")


if __name__ == "__main__":
    unittest.main()
