"""Temporary mock image processing and machine learning functions.

These placeholder implementations allow the backend pipeline and mobile app
to be developed and tested before the real modules are integrated.

Future shared image contract:
    All real model functions will accept an RGB uint8 NumPy array with
    shape (H, W, 3).

Temporary development testing configuration:
    ARTLENS_MOCK_MATCH_MODE controls the mock matcher behavior for manual testing
    only (not real matching logic):
      - "found" (default): returns sample artwork ID 0 with similarity 0.95.
      - "not_found": returns (None, None) to simulate no artwork match.
      - "missing_year": returns sample artwork ID 4 (missing year) with similarity 0.88.
      - "real_metadata_test": returns real dataset index 0 with similarity 0.95
        and instructs the analysis pipeline to read from source="real".
"""

import os


def get_mock_match_mode() -> str:
    """Return the active temporary mock matching mode."""
    return os.getenv("ARTLENS_MOCK_MATCH_MODE", "found").strip().lower()


def preprocess(img, steps=None):
    """Temporary mock preprocessing that returns the input image unchanged."""
    return img


def predict_style(img) -> list[dict]:
    """Temporary mock art style classifier."""
    return [
        {
            "name": "Post-Impressionism",
            "confidence": 0.92,
        }
    ]


def predict_artist(img) -> list[dict]:
    """Temporary mock artist classifier."""
    return [
        {
            "name": "Vincent van Gogh",
            "confidence": 0.86,
        }
    ]


def find_match(img) -> tuple[int | None, float | None]:
    """Temporary mock artwork matcher controlled by ARTLENS_MOCK_MATCH_MODE."""
    mode = get_mock_match_mode()

    if mode == "not_found":
        return (None, None)
    if mode == "missing_year":
        return (4, 0.88)
    if mode == "real_metadata_test":
        return (0, 0.95)
    return (0, 0.95)
