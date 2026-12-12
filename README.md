# ArtLens

ArtLens is a university Image Processing group project for recognizing artworks from photographs. Users can upload or capture an artwork image to run digital image processing (DIP) preprocessing, view top-3 art style predictions, and look up the closest matching artwork's metadata (title, artist, style, genre, and date).

## Architecture

ArtLens uses a single shared Python analysis pipeline (`src/pipeline.py`) that powers both the main Gradio web interface and the optional FastAPI + Expo mobile application:

- **Main Application (`app.py`):** Gradio Blocks interface for desktop and phone browsers, with upload/webcam input, a DIP preprocessing toggle, processed image preview, top-3 style predictions, and an artwork metadata card (`src/card.py`).
- **Shared Analysis Pipeline (`src/pipeline.py`):**
  - Decodes uploaded image bytes with Pillow and applies `ImageOps.exif_transpose` for correct phone photo EXIF orientation.
  - Downscales images so their longest side is at most `1600` pixels (`cv2.INTER_AREA`, preserving aspect ratio, never upscaling).
  - Optionally runs DIP preprocessing (`src/preprocess.py`: painting detection, perspective correction, border trimming, glare removal, white balance, and CLAHE).
  - Runs art style classification (`src/style_model.py`) and artwork matching (`src/matcher.py`).
  - Accepts a match only when the returned index is not `None` and similarity is at least `MATCH_THRESHOLD = 0.75` *(temporary threshold to be tuned once the real matcher is ready)*.
- **Metadata Lookup (`src/metadata.py`):** Reads `data/metadata.csv` lazily on first lookup and caches records in memory per resolved file path for fast dictionary lookups. Normalizes `idx` → `id`, `date` → `year` (e.g., `1997.0` → `"1997"`), and missing values to `None`.
- **Optional Mobile Application (`backend/main.py` + `mobile/`):** A thin FastAPI wrapper around `src/pipeline.py` paired with an Expo React Native mobile app.

## Project Structure

```text
ArtLens/
├── app.py                      # Main Gradio web application
├── requirements.txt            # Shared Python dependencies
├── src/
│   ├── __init__.py
│   ├── preprocess.py           # DIP preprocessing pipeline
│   ├── style_model.py          # ResNet50 art style classifier (14 WikiArt styles)
│   ├── matcher.py              # ResNet50 feature-based artwork matcher
│   ├── metadata.py             # Cached CSV metadata loader and lookup
│   ├── pipeline.py             # Shared image decoding & analysis pipeline
│   └── card.py                 # HTML artwork card renderer for Gradio
├── backend/
│   ├── __init__.py
│   └── main.py                 # Optional FastAPI wrapper around src/pipeline.py
├── mobile/                     # Optional Expo React Native mobile app
│   ├── .env.example            # Backend URL template
│   ├── src/
│   │   ├── app/
│   │   │   ├── _layout.tsx     # Stack navigation layout
│   │   │   ├── index.tsx       # Home screen (camera, gallery, preview, upload)
│   │   │   └── result.tsx      # Analysis results screen
│   │   └── services/
│   │       └── api.ts          # FastAPI client
│   └── package.json
├── tests/
│   ├── __init__.py
│   ├── fixtures/
│   │   └── sample_metadata.csv # Temporary fixture for automated unit tests
│   ├── test_metadata.py        # Metadata & caching unit tests
│   └── test_pipeline.py        # Pipeline, card, and FastAPI unit tests
├── data/                       # Local dataset files (ignored by Git)
├── models/                     # Local model weights (ignored by Git)
├── notebooks/                  # Training and experimentation notebooks
└── docs/                       # Historical development logs
```

## Getting Started (Main Gradio Application)

### 1. Prerequisites
- Python 3.11

### 2. Create a Virtual Environment and Install Dependencies

From the repository root:

```powershell
# Windows (PowerShell)
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
# macOS / Linux
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Add Dataset Metadata and Model Weights

- Download `metadata.csv` (and `splits.csv` if needed) from the team's shared Drive and place it in `data/metadata.csv`.
- Download the trained style classifier weights `style_resnet50.pt` from `artlens/models/` on the shared Drive and place it in `models/style_resnet50.pt` (or set `ARTLENS_STYLE_MODEL`).
- Both `data/` and `models/` are excluded in `.gitignore` and must not be committed to Git.

The Gradio app will still start if `data/metadata.csv`, `models/style_resnet50.pt`, or the matching index files are missing, displaying clear warnings without fabricating results. When the top style confidence is below `0.4`, a low-confidence warning is shown above the top-3 style predictions.

### 4. Run the Gradio Application

```bash
# Local execution (default)
python app.py
```

Open the local URL printed in the terminal (typically `http://127.0.0.1:7860`).

To test from a phone browser, launch with `--share`:

```bash
# Creates a public temporary Gradio link (disabled by default)
python app.py --share
```

In the interface, use the **"Apply DIP preprocessing"** checkbox (enabled by default) to compare results with and without the DIP preprocessing pipeline.

## Running Automated Tests

From the repository root with `.venv` activated:

```bash
python -m unittest discover -s tests -t . -v
```

Tests use fixtures in `tests/fixtures/` and patched stubs, so they do not depend on local `data/metadata.csv` or trained model weights.

## Optional Mobile Application (FastAPI + Expo)

### 1. Start the FastAPI Backend

From the repository root with `.venv` activated:

```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Available endpoints:
- `GET /health` — returns `{"status": "ok"}`.
- `POST /api/analyze` — accepts a multipart image upload under field `file`, returns HTTP `200` with `styles`, `style_confident`, and `match` JSON, HTTP `400` if the file is not a readable image, or HTTP `503` if style inference is unavailable (e.g., missing `models/style_resnet50.pt`).

### 2. Configure and Run the Expo App

1. Copy `mobile/.env.example` to `mobile/.env` and set `EXPO_PUBLIC_API_URL` to your computer's local IP address (e.g., `http://192.168.1.10:8000`).
2. Install dependencies and start Expo:

```bash
cd mobile
npm install
npx expo start
```

3. Scan the QR code with Expo Go on your phone.

## Current Status & Limitations

- **Implemented:** Shared analysis pipeline (`src/pipeline.py`), real DIP preprocessing (`src/preprocess.py`), real ResNet50 art style classification (`src/style_model.py` with `models/style_resnet50.pt` and low-confidence warning below `0.4`), cached real dataset metadata lookup (`src/metadata.py`), Gradio web interface (`app.py`), optional FastAPI + Expo mobile app, and automated unit tests.
- **Current Limitations:** Full artwork matching integration (`models/features.npy` and `models/feature_ids.npy`) and tuning `MATCH_THRESHOLD = 0.75` are scheduled for Day 4. If the matching index files are not present locally, style classification continues to work and the UI clearly reports that artwork matching is unavailable.
