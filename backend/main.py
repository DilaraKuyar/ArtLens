from fastapi import FastAPI, File, UploadFile

try:
    from backend.src.analysis import analyze_artwork as run_artwork_analysis
except ModuleNotFoundError:
    from src.analysis import analyze_artwork as run_artwork_analysis

app = FastAPI(title="Art Recognition API")


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/analyze")
async def analyze_artwork(file: UploadFile = File(...)):
    image_bytes = await file.read()
    return run_artwork_analysis(image_bytes, file.filename)
