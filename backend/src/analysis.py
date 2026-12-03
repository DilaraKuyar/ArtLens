try:
    from backend.src.metadata import get_artwork_metadata
    from backend.src.mock_models import (
        find_match,
        get_mock_match_mode,
        predict_artist,
        predict_style,
        preprocess,
    )
except ModuleNotFoundError:
    from src.metadata import get_artwork_metadata
    from src.mock_models import (
        find_match,
        get_mock_match_mode,
        predict_artist,
        predict_style,
        preprocess,
    )


def analyze_artwork(image_bytes: bytes, filename: str | None) -> dict:
    processed_image = preprocess(image_bytes)
    styles = predict_style(processed_image)
    artists = predict_artist(processed_image)
    match_id, similarity = find_match(processed_image)

    metadata_source = (
        "real" if get_mock_match_mode() == "real_metadata_test" else "sample"
    )
    metadata = (
        get_artwork_metadata(match_id, source=metadata_source)
        if match_id is not None
        else None
    )

    if metadata is not None:
        match = {
            "found": True,
            "id": metadata["id"],
            "title": metadata["title"],
            "artist": metadata["artist"],
            "style": metadata["style"],
            "genre": metadata["genre"],
            "year": metadata["year"],
            "similarity": similarity,
        }
    else:
        match = {
            "found": False,
            "id": None,
            "title": None,
            "artist": None,
            "style": None,
            "genre": None,
            "year": None,
            "similarity": None,
        }

    return {
        "filename": filename,
        "mock": True,
        "styles": styles,
        "artists": artists,
        "match": match,
    }
