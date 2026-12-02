import csv
from pathlib import Path

DEFAULT_METADATA_PATH = (
    Path(__file__).resolve().parent.parent / "fixtures" / "sample_metadata.csv"
)
REQUIRED_COLUMNS = {"id", "title", "artist", "style", "genre", "year"}


def _clean_optional(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped if stripped else None


def load_metadata(csv_path: Path = DEFAULT_METADATA_PATH) -> dict[int, dict]:
    if not csv_path.exists():
        raise FileNotFoundError(f"Metadata CSV file not found: {csv_path}")

    records: dict[int, dict] = {}
    try:
        with csv_path.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            if not reader.fieldnames or not REQUIRED_COLUMNS.issubset(set(reader.fieldnames)):
                raise ValueError(
                    f"Metadata CSV is missing required columns. Expected: {sorted(REQUIRED_COLUMNS)}"
                )

            for line_number, row in enumerate(reader, start=2):
                raw_id = _clean_optional(row.get("id"))
                if raw_id is None:
                    raise ValueError(f"Missing artwork id on line {line_number}")

                try:
                    artwork_id = int(raw_id)
                except ValueError as exc:
                    raise ValueError(
                        f"Invalid integer artwork id '{raw_id}' on line {line_number}"
                    ) from exc

                records[artwork_id] = {
                    "id": artwork_id,
                    "title": _clean_optional(row.get("title")),
                    "artist": _clean_optional(row.get("artist")),
                    "style": _clean_optional(row.get("style")),
                    "genre": _clean_optional(row.get("genre")),
                    "year": _clean_optional(row.get("year")),
                }
    except csv.Error as exc:
        raise ValueError(f"Invalid CSV format in {csv_path}: {exc}") from exc

    return records


def get_artwork_metadata(
    artwork_id: int, csv_path: Path = DEFAULT_METADATA_PATH
) -> dict | None:
    records = load_metadata(csv_path)
    return records.get(artwork_id)
