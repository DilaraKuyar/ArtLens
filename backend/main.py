from fastapi import FastAPI, UploadFile, File

app = FastAPI(title="Art Recognition API")


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/analyze")
async def analyze_artwork(file: UploadFile = File(...)):
    return {
        "filename": file.filename,
        "mock": True,
        "styles": [
            {
                "name": "Post-Impressionism",
                "confidence": 0.92
            }
        ],
        "artists": [
            {
                "name": "Vincent van Gogh",
                "confidence": 0.86
            }
        ],
        "match": {
            "found": True,
            "title": "The Starry Night",
            "similarity": 0.95
        }
    }