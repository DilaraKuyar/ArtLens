import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.metadata import (
    clear_metadata_cache,
    get_artwork_metadata,
    load_metadata,
)

SAMPLE_FIXTURE = Path(__file__).resolve().parent / "fixtures" / "sample_metadata.csv"


class TestMetadata(unittest.TestCase):
    def setUp(self):
        clear_metadata_cache()

    def tearDown(self):
        clear_metadata_cache()

    def test_load_all_five_sample_records(self):
        records = load_metadata(csv_path=SAMPLE_FIXTURE)
        self.assertEqual(len(records), 5)
        self.assertEqual(sorted(records.keys()), [0, 1, 2, 3, 4])

    def test_get_valid_artwork_id(self):
        artwork = get_artwork_metadata(0, csv_path=SAMPLE_FIXTURE)
        self.assertIsNotNone(artwork)
        self.assertEqual(artwork["id"], 0)
        self.assertEqual(artwork["title"], "The Starry Night")
        self.assertEqual(artwork["artist"], "Vincent van Gogh")
        self.assertEqual(artwork["style"], "Post-Impressionism")
        self.assertEqual(artwork["genre"], "landscape")
        self.assertEqual(artwork["year"], "1889")

    def test_get_unknown_artwork_id(self):
        self.assertIsNone(get_artwork_metadata(999, csv_path=SAMPLE_FIXTURE))

    def test_missing_year_returns_none(self):
        artwork = get_artwork_metadata(4, csv_path=SAMPLE_FIXTURE)
        self.assertIsNotNone(artwork)
        self.assertEqual(artwork["title"], "The Great Wave off Kanagawa")
        self.assertIsNone(artwork["year"])

    def test_missing_metadata_file_raises_file_not_found(self):
        missing_path = Path(tempfile.gettempdir()) / "nonexistent_artlens_metadata.csv"
        with self.assertRaises(FileNotFoundError) as ctx:
            load_metadata(csv_path=missing_path)
        self.assertIn("shared Drive", str(ctx.exception))
        self.assertIn("data/", str(ctx.exception))

    def test_invalid_csv_structure_raises_value_error(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_csv = Path(tmpdir) / "bad.csv"
            bad_csv.write_text("id,title\n0,Only Two Columns\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_metadata(csv_path=bad_csv)

            bad_id_csv = Path(tmpdir) / "bad_id.csv"
            bad_id_csv.write_text(
                "id,title,artist,style,genre,year\nabc,Title,Artist,Style,Genre,1900\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_metadata(csv_path=bad_id_csv)

    def test_real_metadata_format_normalization(self):
        real_sample = (
            "idx,title,artist,date,genre,style\n"
            "0,Cornelia Street,John French Sloan,1920,cityscape,New Realism\n"
            '1,"O Diabo, a Paraquedista, Etc",Rene Bertholo,1997.0,figurative,Surrealism\n'
            "2,Milking the Cow ,Yasuo Kuniyoshi,c.1927,genre painting,Expressionism\n"
            "3,Self-portrait,Lajos Tihanyi,None,,Expressionism\n"
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            real_csv = Path(tmpdir) / "metadata.csv"
            real_csv.write_text(real_sample, encoding="utf-8")

            records = load_metadata(csv_path=real_csv)
            self.assertEqual(len(records), 4)

            item0 = get_artwork_metadata(0, csv_path=real_csv)
            self.assertEqual(item0["id"], 0)
            self.assertEqual(item0["title"], "Cornelia Street")
            self.assertEqual(item0["artist"], "John French Sloan")
            self.assertEqual(item0["year"], "1920")
            self.assertEqual(item0["genre"], "cityscape")
            self.assertEqual(item0["style"], "New Realism")

            item1 = get_artwork_metadata(1, csv_path=real_csv)
            self.assertEqual(item1["title"], "O Diabo, a Paraquedista, Etc")
            self.assertEqual(item1["year"], "1997")

            item2 = get_artwork_metadata(2, csv_path=real_csv)
            self.assertEqual(item2["title"], "Milking the Cow")
            self.assertEqual(item2["year"], "c.1927")

            item3 = get_artwork_metadata(3, csv_path=real_csv)
            self.assertIsNone(item3["year"])
            self.assertIsNone(item3["genre"])

    def test_repeated_lookups_use_cache_without_rereading_csv(self):
        with patch.object(csv, "DictReader", wraps=csv.DictReader) as mock_reader:
            first = get_artwork_metadata(0, csv_path=SAMPLE_FIXTURE)
            second = get_artwork_metadata(1, csv_path=SAMPLE_FIXTURE)
            third = get_artwork_metadata(999, csv_path=SAMPLE_FIXTURE)

        self.assertEqual(mock_reader.call_count, 1)
        self.assertEqual(first["title"], "The Starry Night")
        self.assertEqual(second["title"], "Mona Lisa")
        self.assertIsNone(third)

    def test_clear_metadata_cache_reloads_csv(self):
        with patch.object(csv, "DictReader", wraps=csv.DictReader) as mock_reader:
            get_artwork_metadata(0, csv_path=SAMPLE_FIXTURE)
            get_artwork_metadata(1, csv_path=SAMPLE_FIXTURE)
            self.assertEqual(mock_reader.call_count, 1)

            clear_metadata_cache()
            get_artwork_metadata(0, csv_path=SAMPLE_FIXTURE)
            self.assertEqual(mock_reader.call_count, 2)

    def test_caches_are_separate_per_csv_path(self):
        real_sample = (
            "idx,title,artist,date,genre,style\n"
            "0,Cornelia Street,John French Sloan,1920,cityscape,New Realism\n"
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            real_csv = Path(tmpdir) / "metadata.csv"
            real_csv.write_text(real_sample, encoding="utf-8")

            sample_item = get_artwork_metadata(0, csv_path=SAMPLE_FIXTURE)
            real_item = get_artwork_metadata(0, csv_path=real_csv)

        self.assertEqual(sample_item["title"], "The Starry Night")
        self.assertEqual(real_item["title"], "Cornelia Street")


if __name__ == "__main__":
    unittest.main()
