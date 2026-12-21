# ArtLens

ArtLens is a COMP 4360 Image Processing final project for recognizing paintings from photographs. Users can capture or upload an artwork image to run digital image processing (DIP) preprocessing, predict its art movement across 14 WikiArt styles, match the painting against the WikiArt collection, and explore offline English/Turkish art movement guides.

## Architecture

ArtLens uses a shared Python analysis pipeline (`src/pipeline.py`) with two interfaces:

- **Primary Interface — Expo Mobile Application (`mobile/` + `backend/main.py`):**
  - Dark museum-gallery React Native / Expo app with camera viewfinder, library upload, DIP mode selector (`Automatic`, `Full`, `Original`), before-and-after processed image comparison, offline 14-movement English/Turkish knowledge library (`mobile/src/contents/style_knowledge.json`), and local analysis history (`expo-file-system`, up to 100 records, no persistent photo storage).
  - Communicates over LAN with the FastAPI backend (`backend/main.py`), which wraps `src/pipeline.py`.
- **Secondary Testing Interface — Gradio Web App (`app.py`):**
  - Directly calls `src/pipeline.py` for quick local/desktop testing, DIP stage inspection, and sharing via `--share`.
- **Shared Analysis Pipeline (`src/pipeline.py`):**
  - Decodes images with Pillow and `ImageOps.exif_transpose` for phone EXIF orientation, then downscales to at most `1600` px on the longest side (`cv2.INTER_AREA`, no upscaling).
  - Runs DIP preprocessing (`src/preprocess.py`: perspective correction, border trimming, glare removal, white balance, CLAHE, and `auto_select_dip_steps()`).
  - Runs art style classification (`src/style_model.py`, supporting V3 SigLIP-SO400M-384 and V1 CLIP backbones) and low-confidence detection (`is_confident()` / `UNSURE_MESSAGE`).
  - Runs two-stage artwork matching: ResNet50 cosine similarity (`src/matcher.py`, calibrated `MATCH_THRESHOLD = 0.80`) with automatic SIFT RANSAC reranking (`src/local_match.py`, `SIFT_TOP_K = 50`, `SIFT_MIN_INLIERS = 15`) when local reference images (`data/images/*.jpg`) are present.
  - Looks up cached artwork metadata (`src/metadata.py`) from `data/metadata.csv`.

## Project Structure

```text
ArtLens/
├── app.py                              # Secondary Gradio testing interface
├── requirements.txt                    # Shared Python dependencies
├── backend/
│   ├── __init__.py
│   └── main.py                         # FastAPI server wrapping src/pipeline.py
├── mobile/                             # Primary Expo React Native mobile app
│   ├── .env.example                    # Backend LAN URL template
│   ├── src/
│   │   ├── app/
│   │   │   ├── _layout.tsx             # Stack navigation layout
│   │   │   ├── index.tsx               # Home screen, camera viewfinder, DIP selector
│   │   │   ├── result.tsx              # Exhibition label results & DIP comparison
│   │   │   ├── movement.tsx            # Offline EN/TR art movement detail guide
│   │   │   └── history.tsx             # Local analysis history screen
│   │   ├── components/museum/          # Reusable dark museum UI components
│   │   ├── contents/
│   │   │   ├── style_knowledge.json    # Offline 14-movement EN/TR library (schema v1.1)
│   │   │   └── style-knowledge.ts      # Type-safe knowledge accessor
│   │   ├── constants/theme.ts          # Dark museum Palette & Typography tokens
│   │   └── services/
│   │       ├── api.ts                  # FastAPI client (dip_mode + processed preview)
│   │       ├── analysis-session.ts     # In-memory preview session store
│   │       └── history-storage.ts      # Local expo-file-system history persistence
│   └── package.json
├── src/
│   ├── preprocess.py                   # DIP preprocessing & auto_select_dip_steps
│   ├── style_model.py                  # SigLIP / CLIP style classifier
│   ├── style_head.py                   # Classification head architectures
│   ├── matcher.py                      # ResNet50 cosine similarity matcher
│   ├── local_match.py                  # SIFT/ORB RANSAC reranking
│   ├── classical.py                    # Classical HSV/LBP/GLCM + SVM baseline
│   ├── metadata.py                     # Cached CSV metadata loader
│   ├── pipeline.py                     # Shared decoding & analysis pipeline
│   └── card.py                         # HTML card renderer for Gradio
├── tests/                              # Automated Python test suite (pytest / unittest)
├── data/                               # Local dataset files (ignored by Git)
├── models/                             # Local model weights & indexes (ignored by Git)
├── notebooks/                          # Model training & evaluation notebooks
└── docs/                               # Historical development logs & reports
```

## Setup & Local Assets

### 1. Python 3.11 Environment

From the repository root:

```powershell
# Windows (PowerShell)
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Local Model Weights & Dataset Files (Excluded from Git)

Both `models/` and `data/` are excluded in `.gitignore` and must never be committed. Download the required files from the team's shared Drive and place them in the following layout:

```text
models/
  v3_siglip/
    style_clip_head.pt
    siglip_so400m_384_ft/
      config.json
      model.safetensors
  features.npy
  feature_ids.npy
```

*(Note: Keep the V3 SigLIP model inside `models/v3_siglip/` separate from any earlier V1 CLIP files placed directly under `models/`.)*

For dataset metadata and optional SIFT reranking:
- Place `metadata.csv` (and `splits.csv` if needed) in `data/metadata.csv`.
- *(Optional)* Place reference artwork images (`data/images/<idx>.jpg`) to enable automatic SIFT RANSAC reranking over the top-50 CNN candidates.

## Running the Primary Expo Mobile Application

### 1. Start the FastAPI Backend (with V3 SigLIP Selected)

On Windows PowerShell, select the V3 SigLIP model directory before starting FastAPI:

```powershell
.\.venv\Scripts\Activate.ps1
$env:ARTLENS_STYLE_MODEL_DIR="models\v3_siglip"
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Available endpoints:
- `GET /health` — returns `{"status": "ok"}`.
- `POST /api/analyze` — accepts multipart `file`, optional `dip_mode` (`auto`, `full`, `off`; defaults to `full` for backward compatibility with clients omitting `dip_mode`), and optional `include_processed_image` (`false` by default; returns an in-memory base64 JPEG preview when `true`). Returns HTTP `400` for invalid images/modes and HTTP `503` if style inference is unavailable.

### 2. Configure and Start Expo

1. Copy `mobile/.env.example` to `mobile/.env` and set `EXPO_PUBLIC_API_URL` to your computer's LAN IP (e.g., `http://192.168.1.10:8000`).
2. Install dependencies and start Expo:

```powershell
cd mobile
npm install
npx expo start
```

3. Scan the QR code with Expo Go on your phone.

### Mobile Features
- **DIP Modes:** Choose **Automatic** (Expo default — adapts to photo conditions), **Full** (complete DIP pipeline), or **Original** (DIP disabled).
- **Before-and-After Comparison:** Collapsible **Image Processing** card comparing the original photo with the actual backend-processed JPEG preview.
- **Offline Art Movement Library:** Tap any of the top-3 predicted movements to explore all 14 movements offline in English or Turkish (definition, history, traditions, visual characteristics, timeline, artists, example artwork, related movements, legacy, visitor tip, and museum sources).
- **Local History:** Saves up to 100 completed analyses privately on the device (`expo-file-system`) without storing full photographs or base64 previews, with individual deletion and Clear All.

## Running the Secondary Gradio Interface

```powershell
.\.venv\Scripts\Activate.ps1
$env:ARTLENS_STYLE_MODEL_DIR="models\v3_siglip"

# Local only (default)
python app.py

# Public temporary Gradio share link
python app.py --share
```

## Automated Tests

From the repository root:

```powershell
# Full Python test suite
python -m pytest -q

# Mobile TypeScript type check
cd mobile
npx tsc --noEmit
```
