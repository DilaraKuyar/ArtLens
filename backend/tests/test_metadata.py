import tempfile
import unittest
from pathlib import Path

from backend.src.metadata import get_artwork_metadata, load_metadata


class TestMetadata(unittest.TestCase):
    def test_load_all_five_sample_records(self):
        records = load_metadata()
        self.assertEqual(len(records), 5)
        self.assertEqual(sorted(records.keys()), [0, 1, 2, 3, 4])

    def test_get_valid_artwork_id(self):
        artwork = get_artwork_metadata(0)
        self.assertIsNotNone(artwork)
        self.assertEqual(artwork["id"], 0)
        self.assertEqual(artwork["title"], "The Starry Night")
        self.assertEqual(artwork["artist"], "Vincent van Gogh")
        self.assertEqual(artwork["style"], "Post-Impressionism")
        self.assertEqual(artwork["genre"], "landscape")
        self.assertEqual(artwork["year"], "1889")

    def test_get_unknown_artwork_id(self):
        self.assertIsNone(get_artwork_metadata(999))

    def test_missing_year_returns_none(self):
        artwork = get_artwork_metadata(4)
        self.assertIsNotNone(artwork)
        self.assertEqual(artwork["title"], "The Great Wave off Kanagawa")
        self.assertIsNone(artwork["year"])

    def test_missing_metadata_file_raises_file_not_found(self):
        missing_path = Path(tempfile.gettempdir()) / "nonexistent_artlens_metadata.csv"
        with self.assertRaises(FileNotFoundError):
            load_metadata(missing_path)

    def test_invalid_csv_structure_raises_value_error(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_csv = Path(tmpdir) / "bad.csv"
            bad_csv.write_text("id,title\n0,Only Two Columns\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_metadata(bad_csv)

            bad_id_csv = Path(tmpdir) / "bad_id.csv"
            bad_id_csv.write_text(
                "id,title,artist,style,genre,year\nabc,Title,Artist,Style,Genre,1900\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_metadata(bad_id_csv)


if __name__ == "__main__":
    unittest.main()
