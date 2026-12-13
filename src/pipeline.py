"""Shared ArtLens image decoding and analysis pipeline."""

from io import BytesIO

import cv2
import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from src.matcher import find_match
from src.metadata import get_artwork_metadata
from src.preprocess import preprocess
from src.style_model import UNSURE_MESSAGE, is_confident, predict_style

MAX_IMAGE_SIDE = 1600

# Calibrated similarity threshold for accepting a CNN artwork match
# (tuned on 43 real A4 photos vs 40 out-of-dataset images in kisi3_gun5_eval_threshold.ipynb:
# OOD FPR = 5.0%, precision = 77.8%, 0 wrong-in-dataset matches).
MATCH_THRESHOLD = 0.80


def decode_image(image_bytes: bytes) -> np.ndarray | None:
    """Decode raw image bytes into an RGB uint8 NumPy array (H, W, 3).

    Applies EXIF orientation correction so mobile photos are oriented properly.
    Returns None if the bytes cannot be decoded as a valid image.
    """
    if not image_bytes:
        return None

    try:
        with Image.open(BytesIO(image_bytes)) as pil_img:
            oriented = ImageOps.exif_transpose(pil_img)
            rgb = oriented.convert("RGB")
            return np.asarray(rgb, dtype=np.uint8)
    except (UnidentifiedImageError, OSError, ValueError, TypeError):
        return None


def _downscale_if_needed(img: np.ndarray, max_side: int = MAX_IMAGE_SIDE) -> np.ndarray:
    """Downscale image so its longest side is at most max_side without upscaling."""
    h, w = img.shape[:2]
    longest = max(h, w)
    if longest <= max_side:
        return img

    scale = max_side / float(longest)
    new_w = max(1, int(round(w * scale)))
    new_h = max(1, int(round(h * scale)))
    return cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)


def _empty_match() -> dict:
    return {
        "found": False,
        "id": None,
        "title": None,
        "artist": None,
        "style": None,
        "genre": None,
        "year": None,
        "similarity": None,
    }


def analyze(
    img: np.ndarray,
    use_dip: bool = True,
    dip_steps: list[str] | None = None,
    match_threshold: float | None = None,
) -> tuple[np.ndarray, dict]:
    """Run the shared analysis pipeline on an RGB uint8 NumPy image.

    Returns:
        (processed_img, result) where result is a JSON-serializable dict with
        "styles", "style_confident", and "match" keys, plus optional warning/error
        fields when confidence is low or required assets/dependencies are missing.
    """
    resized_img = _downscale_if_needed(img)
    if use_dip:
        processed_img = (
            preprocess(resized_img)
            if dip_steps is None
            else preprocess(resized_img, steps=dip_steps)
        )
    else:
        processed_img = resized_img

    styles: list[dict] = []
    style_confident = False
    style_error: str | None = None
    try:
        raw_styles = predict_style(processed_img)
        styles = [
            {"name": str(name), "confidence": float(confidence)}
            for name, confidence in raw_styles
        ]
        style_confident = bool(is_confident(styles))
    except (FileNotFoundError, ModuleNotFoundError) as exc:
        style_error = str(exc)

    match = _empty_match()
    match_error: str | None = None
    metadata_error: str | None = None
    try:
        raw_index, raw_similarity = find_match(processed_img)
    except (FileNotFoundError, ModuleNotFoundError, ValueError, OSError) as exc:
        raw_index, raw_similarity = None, None
        match_error = str(exc)

    threshold = MATCH_THRESHOLD if match_threshold is None else float(match_threshold)
    if raw_index is not None and raw_similarity is not None:
        similarity = float(raw_similarity)
        if similarity >= threshold:
            artwork_id = int(raw_index)
            try:
                metadata = get_artwork_metadata(artwork_id)
            except FileNotFoundError as exc:
                metadata = None
                metadata_error = str(exc)

            if metadata is not None:
                match = {
                    "found": True,
                    "id": int(metadata["id"]),
                    "title": metadata["title"],
                    "artist": metadata["artist"],
                    "style": metadata["style"],
                    "genre": metadata["genre"],
                    "year": metadata["year"],
                    "similarity": similarity,
                }

    result: dict = {
        "styles": styles,
        "style_confident": style_confident,
        "match": match,
    }
    if styles and not style_confident:
        result["style_warning"] = UNSURE_MESSAGE
    if style_error is not None:
        result["style_error"] = style_error
    if match_error is not None:
        result["match_error"] = match_error
    if metadata_error is not None:
        result["metadata_error"] = metadata_error

    return processed_img, result
