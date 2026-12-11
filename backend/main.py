from fastapi import FastAPI, File, HTTPException, UploadFile

from src.pipeline import analyze, decode_image

app = FastAPI(title="Art Recognition API")


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/analyze")
async def analyze_artwork(file: UploadFile = File(...)):
    image_bytes = await file.read()
    img = decode_image(image_bytes)
    if img is None:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is not a valid readable image.",
        )

    _processed_img, result = analyze(img)
    if "style_error" in result:
        raise HTTPException(
            status_code=503,
            detail=result["style_error"],
        )
    return result
