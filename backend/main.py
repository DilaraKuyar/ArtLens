import base64
from io import BytesIO

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from PIL import Image

from src.pipeline import analyze, decode_image

app = FastAPI(title="Art Recognition API")

DIP_MODES: dict[str, tuple[bool, bool]] = {
    "auto": (True, True),
    "full": (True, False),
    "off": (False, False),
}

PREVIEW_MAX_SIDE = 800
PREVIEW_JPEG_QUALITY = 82


def _encode_processed_preview(img) -> dict | None:
    """Encode an RGB uint8 NumPy array as an in-memory base64 JPEG preview."""
    try:
        pil_img = Image.fromarray(img).convert("RGB")
        w, h = pil_img.size
        longest = max(w, h)
        if longest > PREVIEW_MAX_SIDE:
            scale = PREVIEW_MAX_SIDE / float(longest)
            new_size = (max(1, int(round(w * scale))), max(1, int(round(h * scale))))
            pil_img = pil_img.resize(new_size, Image.Resampling.LANCZOS)

        buf = BytesIO()
        pil_img.save(buf, format="JPEG", quality=PREVIEW_JPEG_QUALITY)
        encoded = base64.b64encode(buf.getvalue()).decode("ascii")
        out_w, out_h = pil_img.size
        return {
            "mime_type": "image/jpeg",
            "base64": encoded,
            "width": out_w,
            "height": out_h,
        }
    except Exception:
        return None


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/analyze")
async def analyze_artwork(
    file: UploadFile = File(...),
    dip_mode: str = Form("auto"),
    include_processed_image: bool = Form(False),
):
    mode = dip_mode.strip().lower()
    if mode not in DIP_MODES:
        raise HTTPException(
            status_code=400,
            detail="Invalid dip_mode. Expected one of: auto, full, off.",
        )

    image_bytes = await file.read()
    img = decode_image(image_bytes)
    if img is None:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is not a valid readable image.",
        )

    use_dip, auto_dip = DIP_MODES[mode]
    processed_img, result = analyze(img, use_dip=use_dip, auto_dip=auto_dip)
    if "style_error" in result:
        raise HTTPException(
            status_code=503,
            detail=result["style_error"],
        )

    if include_processed_image:
        response = dict(result)
        preview = _encode_processed_preview(processed_img)
        if preview is not None:
            response["processed_image"] = preview
        return response

    return result
