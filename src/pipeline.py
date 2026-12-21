"""Shared ArtLens image decoding and analysis pipeline."""

from io import BytesIO
import os
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from src.local_match import find_match_reranked
from src.matcher import find_match
from src.metadata import get_artwork_metadata
from src.preprocess import auto_select_dip_steps, match_steps, preprocess
from src.style_model import UNSURE_MESSAGE, is_confident, predict_style

MAX_IMAGE_SIDE = 1600

# Calibrated similarity threshold for accepting a CNN artwork match
# (tuned on 43 real A4 photos vs 40 out-of-dataset images in kisi3_gun5_eval_threshold.ipynb:
# OOD FPR = 5.0%, precision = 77.8%, 0 wrong-in-dataset matches).
MATCH_THRESHOLD = 0.80

# Calibrated SIFT RANSAC inlier threshold over ResNet50 top-50 candidates
# (43 real A4 photos vs 40 OOD: ROC-AUC = 0.969, Precision = 97.3%, Recall = 83.7%, F1 = 0.900).
SIFT_MIN_INLIERS = 15
SIFT_TOP_K = 50
DEFAULT_IMAGES_DIR = Path(
    os.environ.get(
        "ARTLENS_IMAGES_DIR",
        Path(__file__).resolve().parent.parent / "data" / "images",
    )
)

_DEFAULT_FIND_MATCH = find_match
_SIFT_FEATURE_CACHE: dict = {}


def _resolve_images_dir() -> Path:
    env_val = os.environ.get("ARTLENS_IMAGES_DIR")
    return Path(env_val).resolve() if env_val else Path(DEFAULT_IMAGES_DIR).resolve()


def has_reference_images(images_dir: Path | None = None) -> bool:
    """Return True if local reference artwork images (data/images/*.jpg) are available."""
    target = images_dir if images_dir is not None else _resolve_images_dir()
    if not target.is_dir():
        return False
    return next(target.glob("*.jpg"), None) is not None


def load_reference_artwork(artwork_id: int, images_dir: Path | None = None) -> np.ndarray | None:
    """Load a reference artwork RGB uint8 image from data/images/{idx}.jpg if present."""
    target = images_dir if images_dir is not None else _resolve_images_dir()
    img_path = target / f"{int(artwork_id)}.jpg"
    if not img_path.is_file():
        return None
    buf = np.fromfile(str(img_path), dtype=np.uint8)
    if buf.size == 0:
        return None
    bgr = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    if bgr is None:
        return None
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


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
    use_sift: bool = True,
    auto_dip: bool = True,
) -> tuple[np.ndarray, dict]:
    """Run the shared analysis pipeline on an RGB uint8 NumPy image.

    Returns:
        (processed_img, result) where result is a JSON-serializable dict with
        "styles", "style_confident", and "match" keys, plus optional warning/error
        fields when confidence is low or required assets/dependencies are missing.

    DIP: by default (auto_dip=True, dip_steps=None) the steps are chosen per image by
    auto_select_dip_steps: digital images are returned untouched (or only cropped when they
    have flat margins), camera photos get the painting cropped and rectified, plus a
    paper-white colour fix that is used for the style model only (matching uses the
    uncorrected crop, see preprocess.match_steps). Pass
    dip_steps to force a fixed list (ablation), or auto_dip=False with dip_steps=None to
    apply all steps.
    """
    resized_img = _downscale_if_needed(img)
    match_img = None
    if use_dip:
        if auto_dip and dip_steps is None:
            steps, _ = auto_select_dip_steps(resized_img)
        else:
            steps = dip_steps
        processed_img = preprocess(resized_img, steps=steps)
        # Stil modeline özgü renk düzeltmesi (paper_white) eşleştirme girdisine uygulanmaz.
        if steps is not None and match_steps(steps) != list(steps):
            match_img = preprocess(resized_img, steps=match_steps(steps))
    else:
        processed_img = resized_img
    if match_img is None:
        match_img = processed_img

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
    threshold = MATCH_THRESHOLD if match_threshold is None else float(match_threshold)
    accepted_idx: int | None = None
    accepted_similarity: float | None = None

    images_dir = _resolve_images_dir()
    run_sift = (
        use_sift
        and (find_match is _DEFAULT_FIND_MATCH)
        and has_reference_images(images_dir)
    )

    if run_sift:
        try:
            sift_res = find_match_reranked(
                match_img,
                image_loader=lambda idx: load_reference_artwork(idx, images_dir=images_dir),
                method="sift",
                cnn_top_k=SIFT_TOP_K,
                min_inliers=SIFT_MIN_INLIERS,
                cnn_fallback_threshold=threshold,
                feature_cache=_SIFT_FEATURE_CACHE,
            )
            if sift_res.get("found") and sift_res.get("idx") is not None:
                accepted_idx = int(sift_res["idx"])
                accepted_similarity = float(sift_res["cnn_score"])
        except (FileNotFoundError, ModuleNotFoundError, ValueError, OSError) as exc:
            match_error = str(exc)
    else:
        try:
            raw_index, raw_similarity = find_match(match_img)
        except (FileNotFoundError, ModuleNotFoundError, ValueError, OSError) as exc:
            raw_index, raw_similarity = None, None
            match_error = str(exc)

        if raw_index is not None and raw_similarity is not None:
            similarity = float(raw_similarity)
            if similarity >= threshold:
                accepted_idx = int(raw_index)
                accepted_similarity = similarity

    if accepted_idx is not None and accepted_similarity is not None:
        try:
            metadata = get_artwork_metadata(accepted_idx)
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
                "similarity": accepted_similarity,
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
