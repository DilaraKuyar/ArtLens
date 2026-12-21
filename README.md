# ArtLens

ArtLens is a university Image Processing group project (COMP 4360, Yaşar University) for recognizing paintings from photographs. Users can capture or upload an artwork image to run digital image processing (DIP) preprocessing, predict its art movement across 14 WikiArt styles, match the painting against the WikiArt collection, and explore offline English/Turkish art movement guides.

## Architecture

ArtLens uses a single shared Python analysis pipeline (`src/pipeline.py`) with two interfaces:

- **Primary Interface — Expo Mobile Application (`mobile/` + `backend/main.py`):**
  - Dark museum-gallery React Native / Expo app with camera viewfinder, library upload, DIP mode selector (`Automatic`, `Full`, `Original`), before-and-after processed image comparison, offline 14-movement English/Turkish knowledge library (`mobile/src/contents/style_knowledge.json`), and local analysis history (`expo-file-system`, up to 100 records, no persistent photo storage).
  - Communicates over LAN with the FastAPI backend (`backend/main.py`), which wraps `src/pipeline.py`.
- **Secondary Testing Interface — Gradio Web App (`app.py`):**
  - Directly calls `src/pipeline.py` for local/desktop testing, DIP stage inspection, per-step DIP ablation toggles, and temporary public links via `--share`.
- **Shared Analysis Pipeline (`src/pipeline.py`):**
  - Decodes uploaded image bytes with Pillow and applies `ImageOps.exif_transpose` for correct phone photo EXIF orientation.
  - Downscales images so their longest side is at most `1600` pixels (`cv2.INTER_AREA`, preserving aspect ratio, never upscaling).
  - Runs DIP preprocessing (`src/preprocess.py`) with automatic step selection (`auto_select_dip_steps`, enabled by default in `analyze(use_dip=True, auto_dip=True)`):
    - Digital images (screenshots, downloaded artworks) are returned untouched, or only cropped without resampling when they have flat margins.
    - Camera photos have the painting located via nested detection (through A4 paper, frame, mat, screen bezel, or wall; supporting both rectangles and oval/tondo paintings) and cropped with perspective correction.
    - Paper-white color correction (`paper_white`) is applied for the style model only; artwork matching uses the uncorrected crop via `preprocess.match_steps(steps)`.
    - Glare removal, white balance, and CLAHE remain available as manual steps for ablation.
  - Runs art style classification (`src/style_model.py`, supporting V3 SigLIP-SO400M-384 and V1 fine-tuned CLIP ViT-L/14 backbones) with low-confidence detection (`is_confident()` / `UNSURE_MESSAGE`).
  - Runs two-stage artwork matching: ResNet50 cosine similarity (`src/matcher.py`, calibrated `MATCH_THRESHOLD = 0.80`) with automatic SIFT RANSAC reranking (`src/local_match.py`, `SIFT_TOP_K = 50`, `SIFT_MIN_INLIERS = 15`) when local reference images (`data/images/*.jpg`) are present.
  - Looks up cached artwork metadata (`src/metadata.py`) from `data/metadata.csv` lazily in memory per resolved file path, normalizing `idx` → `id`, `date` → `year` (e.g., `1997.0` → `"1997"`), and missing values to `None`.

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
│   ├── __init__.py
│   ├── preprocess.py                   # DIP preprocessing, auto_select_dip_steps & match_steps
│   ├── style_model.py                  # SigLIP / CLIP style classifier (14 WikiArt styles)
│   ├── style_head.py                   # Classification heads (MLP and linear)
│   ├── clip_train.py                   # Training/evaluation helpers for the style model
│   ├── photo_aug.py                    # Synthetic phone-photo distortions and A4 print simulation
│   ├── classical.py                    # Classical HSV + LBP + GLCM features and SVM baseline
│   ├── matcher.py                      # ResNet50 feature-based artwork matcher (top-k cosine)
│   ├── local_match.py                  # SIFT / ORB + RANSAC reranking on top-50 CNN candidates
│   ├── eval_matching.py                # Retrieval metrics (Top-1/5, MRR) and threshold tuning
│   ├── metadata.py                     # Cached CSV metadata loader and lookup
│   ├── pipeline.py                     # Shared image decoding & analysis pipeline
│   └── card.py                         # HTML artwork card renderer for Gradio
├── tests/                              # Automated Python test suite (pytest / unittest)
├── tools/                              # DIP visualization and evaluation scripts (show_steps.py, eval_dip.py)
├── data/                               # Local dataset files (ignored by Git)
├── models/                             # Local model weights & indexes (ignored by Git)
├── notebooks/                          # Model training & evaluation notebooks
└── docs/                               # Historical development logs & report skeleton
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

```bash
# macOS / Linux
python3.11 -m venv .venv
source .venv/bin/activate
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
- `POST /api/analyze` — accepts multipart `file`, optional `dip_mode` (`auto`, `full`, `off`), and optional `include_processed_image` (`false` by default; returns an in-memory base64 JPEG preview when `true`). Returns HTTP `400` for invalid images/modes and HTTP `503` if style inference is unavailable.
  - *Note on defaults:* While `src/pipeline.py` defaults to automatic DIP (`use_dip=True, auto_dip=True`), `backend/main.py` currently defaults `dip_mode` to `full` (`use_dip=True, auto_dip=False`) for backward compatibility with API clients omitting `dip_mode`. The Expo app explicitly sends `dip_mode=auto` by default.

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
- **DIP Modes:** Choose **Automatic** (Expo default — adapts to digital vs. camera photos), **Full** (complete DIP pipeline), or **Original** (DIP disabled).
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

In Gradio, the **"Apply DIP preprocessing"** checkbox is enabled by default (using automatic step selection, with an expandable **"DIP Steps (Advanced)"** panel to toggle individual steps for ablation).

## Running Automated Tests

From the repository root with `.venv` activated:

```powershell
# Full Python test suite
python -m pytest -q

# Mobile TypeScript type check
cd mobile
npx tsc --noEmit
```

Python tests use fixtures in `tests/fixtures/`, small fake models, and patched stubs, so they do not depend on local `data/metadata.csv` or trained model weights.

## Style Model and Evaluation Results

The V1 CLIP style model was selected in `notebooks/04_model_secimi_colab.ipynb` (comparing frozen CLIP + MLP, fine-tuned CLIP + MLP, and ResNet50 ensembles), and V3 SigLIP-SO400M-384 support was added subsequently for higher accuracy:

- **V1 CLIP ViT-L/14 + MLP (test split, 4,280 images, top-1 / top-3):** clean `0.761 / 0.946` · generic distortions `0.721 / 0.930` · simulated A4 photos `0.684 / 0.917` (earlier ResNet50: `0.630 / 0.869` on clean images).
- **Real phone photos of A4 prints (45 photos, 34 artworks, V1 CLIP):** DIP off top-1 `0.51` / top-3 `0.73` · DIP on top-1 `0.53` / top-3 `0.89`.
- **Artwork matching on the same photos (43 indexed A4 photos, top-1 / top-5):** ResNet50 cosine only `0.093 / 0.163` (DIP off) → `0.558 / 0.605` (DIP on); adding SIFT + RANSAC on top-50 CNN candidates reaches **`0.860 / 0.860`** (ORB: `0.837 / 0.860`).
- **Out-of-dataset threshold calibration (43 in-dataset vs. 40 OOD):** CNN cosine `ROC-AUC = 0.624` (`MATCH_THRESHOLD = 0.80` → OOD FPR `5.0%`); SIFT RANSAC inliers `ROC-AUC = 0.969` (`min_inliers = 15` → Precision `97.3%`, Recall `83.7%`, F1 `0.900`, OOD FPR `2.5%`).

Full numbers are in `models/style_results.md` on the shared Drive.

## Current Status & Limitations

- **Implemented:** Shared analysis pipeline (`src/pipeline.py`), redesigned DIP preprocessing (`src/preprocess.py` with automatic step selection, nested/oval painting detection, digital-vs-camera handling, and style-only `paper_white` correction), V3 SigLIP / V1 CLIP style classification (`src/style_model.py`), classical HSV+LBP+GLCM SVM baseline (`src/classical.py`), ResNet50 feature-based artwork matching (`src/matcher.py`), SIFT/ORB top-50 verification (`src/local_match.py`), threshold tuning utilities (`src/eval_matching.py`), cached dataset metadata lookup (`src/metadata.py`), primary Expo mobile app + FastAPI backend, secondary Gradio interface (`app.py`), report skeleton (`docs/report_skeleton.md`), and automated unit tests.
- **Limitations:** Real phone photographs remain harder than simulated A4 photographs due to uncontrolled lighting, glare, and camera optics. Artwork matching depends strongly on DIP perspective correction, and CNN cosine thresholding alone (`MATCH_THRESHOLD = 0.80`) has lower recall than SIFT RANSAC verification (`min_inliers = 15`, F1 `0.900`).

## Team

- **Person 1 — Cihan Kudret Malçok:** data preparation, style classification models (ResNet, CLIP, SigLIP), model selection.
- **Person 2 — Miray Yıldırım:** DIP preprocessing (`src/preprocess.py`).
- **Person 3 — Dilara Kuyar:** classical features, SVM baseline and artwork matching (`src/classical.py`, `src/matcher.py`, `src/local_match.py`).
- **Person 4 — İsmail Buğra Akgün:** Expo mobile app, FastAPI backend, Gradio interface, and system integration.
