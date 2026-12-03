import csv
import re
from pathlib import Path

SAMPLE_METADATA_PATH = (
    Path(__file__).resolve().parent.parent / "fixtures" / "sample_metadata.csv"
)
REAL_METADATA_PATH = (
    Path(__file__).resolve().parent.parent.parent / "data" / "metadata.csv"
)
DEFAULT_METADATA_PATH = SAMPLE_METADATA_PATH

SAMPLE_COLUMNS = {"id", "title", "artist", "style", "genre", "year"}
REAL_COLUMNS = {"idx", "title", "artist", "style", "genre", "date"}
MISSING_SENTINELS = {"none", "nan", "null"}

_METADATA_CACHE: dict[Path, dict[int, dict]] = {}


def clear_metadata_cache() -> None:
    """Clear all cached metadata dictionaries."""
    _METADATA_CACHE.clear()


def _resolve_metadata_path(csv_path: Path | None, source: str) -> Path:
    if csv_path is not None:
        return csv_path
    if source == "sample":
        return SAMPLE_METADATA_PATH
    if source == "real":
        return REAL_METADATA_PATH
    raise ValueError(f"Unknown metadata source '{source}'. Expected 'sample' or 'real'.")


def _clean_optional(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    if not stripped or stripped.lower() in MISSING_SENTINELS:
        return None
    return stripped


def _normalize_year(value: str | None) -> str | None:
    cleaned = _clean_optional(value)
    if cleaned is None:
        return None
    if re.fullmatch(r"\d+\.0+", cleaned):
        return cleaned.split(".", 1)[0]
    return cleaned


def load_metadata(
    csv_path: Path | None = None, source: str = "sample"
) -> dict[int, dict]:
    target_path = _resolve_metadata_path(csv_path, source).resolve()
    if target_path in _METADATA_CACHE:
        return _METADATA_CACHE[target_path]

    if not target_path.exists():
        raise FileNotFoundError(f"Metadata CSV file not found: {target_path}")

    records: dict[int, dict] = {}
    try:
        with target_path.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            fieldnames = set(reader.fieldnames or [])

            if SAMPLE_COLUMNS.issubset(fieldnames):
                id_col, year_col = "id", "year"
            elif REAL_COLUMNS.issubset(fieldnames):
                id_col, year_col = "idx", "date"
            else:
                raise ValueError(
                    "Metadata CSV is missing required columns. "
                    f"Expected {sorted(SAMPLE_COLUMNS)} or {sorted(REAL_COLUMNS)}"
                )

            for line_number, row in enumerate(reader, start=2):
                raw_id = _clean_optional(row.get(id_col))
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
                    "year": _normalize_year(row.get(year_col)),
                }
    except csv.Error as exc:
        raise ValueError(f"Invalid CSV format in {target_path}: {exc}") from exc

    _METADATA_CACHE[target_path] = records
    return records


def get_artwork_metadata(
    artwork_id: int, csv_path: Path | None = None, source: str = "sample"
) -> dict | None:
    records = load_metadata(csv_path=csv_path, source=source)
    return records.get(artwork_id)
