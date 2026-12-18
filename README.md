# ArtLens

ArtLens is a university Image Processing group project (COMP 4360, Yaşar University) for recognizing artworks from photographs. Users can upload or capture an artwork image to run digital image processing (DIP) preprocessing, view top-3 art style predictions, and look up the closest matching artwork's metadata (title, artist, style, genre, and date).

## Architecture

ArtLens uses a single shared Python analysis pipeline (`src/pipeline.py`) that powers both the main Gradio web interface and the optional FastAPI + Expo mobile application:

- **Main Application (`app.py`):** Gradio Blocks interface for desktop and phone browsers, with upload/webcam input, a DIP preprocessing toggle, processed image preview, top-3 style predictions, and an artwork metadata card (`src/card.py`).
- **Shared Analysis Pipeline (`src/pipeline.py`):**
  - Decodes uploaded image bytes with Pillow and applies `ImageOps.exif_transpose` for correct phone photo EXIF orientation.
  - Downscales images so their longest side is at most `1600` pixels (`cv2.INTER_AREA`, preserving aspect ratio, never upscaling).
  - Runs DIP preprocessing (`src/preprocess.py`) with automatic step selection (`auto_select_dip_steps`): digital images (screenshots, downloaded artworks) are returned untouched, or only cropped without resampling when they have flat margins; camera photos get the painting located (nested search through A4 paper, frame, mat, screen bezel or wall; rectangles and oval/tondo paintings) and cropped with perspective correction. Glare removal, white balance and CLAHE remain available as manual steps for ablation. DIP is on by default; users can toggle it off or choose individual steps in the interface.
  - Runs art style classification (`src/style_model.py`: fine-tuned CLIP ViT-L/14 encoder + MLP head, top-3 styles) and artwork matching (`src/matcher.py`).
  - Accepts a match only when the returned index is not `None` and similarity is at least `MATCH_THRESHOLD = 0.80` *(calibrated on 43 real A4 photos vs. 40 out-of-dataset images: OOD FPR = 5.0%, precision = 77.8%)*.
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
│   ├── style_model.py          # Art style classifier: CLIP ViT-L/14 + head (14 WikiArt styles)
│   ├── style_head.py           # Classification heads (MLP and linear) shared by training and app
│   ├── clip_train.py           # Training/evaluation helpers for the style model (used by notebooks)
│   ├── photo_aug.py            # Synthetic phone-photo distortions and A4 print simulation
│   ├── classical.py            # Classical HSV + LBP + GLCM features and SVM baseline
│   ├── matcher.py              # ResNet50 feature-based artwork matcher (top-k cosine)
│   ├── local_match.py          # SIFT / ORB + RANSAC reranking on top-50 CNN candidates
│   ├── eval_matching.py        # Retrieval metrics (Top-1/5, MRR) and threshold tuning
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
│   ├── test_pipeline.py        # Pipeline, card, and FastAPI unit tests
│   ├── test_preprocess.py      # DIP preprocessing tests
│   ├── test_classical.py       # Classical features & SVM unit tests
│   ├── test_matcher.py         # Artwork matcher tests
│   ├── test_local_match.py     # SIFT / ORB top-50 reranking tests
│   ├── test_eval_matching.py   # Retrieval metrics & threshold tuning tests
│   ├── test_style_model.py     # Style model loading/inference tests (small fake encoder)
│   ├── test_clip_train.py      # Training, selection and A4-set helper tests
│   └── test_photo_aug.py       # Photo distortion / A4 simulation tests
├── data/                       # Local dataset files (ignored by Git)
├── models/                     # Local model weights (ignored by Git)
├── notebooks/
│   ├── 01_data_prep.ipynb      # Dataset preparation (14 styles x 2,038 images, split seed 42)
│   ├── 02_train_style.ipynb    # ResNet50 / ResNet18 baselines
│   ├── 03_clip_style.ipynb     # Frozen CLIP + linear head experiments
│   ├── 04_model_secimi_colab.ipynb  # FINAL: model selection, saving, real-photo test (Colab)
│   └── kisi3_*.ipynb           # Classical features, SVM and matching index (Person 3)
└── docs/                       # Development logs, design and plan documents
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
- Download the following from `artlens/models/` on the shared Drive into the repository's `models/` folder:

  | File | Size | Used by |
  |---|---|---|
  | `style_clip_head.pt` | 2.4 MB | style model (head, settings, threshold) |
  | `clip_vitl14_ft/` (folder: `config.json`, `model.safetensors`) | 1.2 GB | style model (fine-tuned CLIP encoder) |
  | `features.npy`, `feature_ids.npy` | 117 MB | artwork matching index |

  The style model reads `models/style_clip_head.pt`, which names the CLIP folder it needs (`clip_vitl14_ft`). Another folder can be used with the `ARTLENS_STYLE_MODEL_DIR` environment variable. The model is loaded from local files only, so the app works without an internet connection. `style_resnet50.pt` is no longer needed by the app.
- Both `data/` and `models/` are excluded in `.gitignore` and must not be committed to Git.

The Gradio app will still start if `data/metadata.csv`, the style model files, or the matching index files are missing or damaged, displaying clear warnings without fabricating results. When the top style confidence is below `0.4`, a low-confidence warning is shown above the top-3 style predictions.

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

In the interface, the **"Apply DIP preprocessing"** checkbox is on by default (with an expandable **"DIP Steps (Advanced)"** panel to toggle each step individually). Uncheck it and press **Analyze** again to compare results without DIP.

## Running Automated Tests

From the repository root with `.venv` activated:

```bash
pip install pytest
python -m pytest -q
```

Tests use fixtures in `tests/fixtures/`, small fake models and patched stubs, so they do not depend on local `data/metadata.csv` or trained model weights (127 tests).

## Optional Mobile Application (FastAPI + Expo)

### 1. Start the FastAPI Backend

From the repository root with `.venv` activated:

```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Available endpoints:
- `GET /health` — returns `{"status": "ok"}`.
- `POST /api/analyze` — accepts a multipart image upload under field `file`, returns HTTP `200` with `styles`, `style_confident`, and `match` JSON, HTTP `400` if the file is not a readable image, or HTTP `503` if style inference is unavailable (e.g., missing or damaged style model files in `models/`).

### 2. Configure and Run the Expo App

1. Copy `mobile/.env.example` to `mobile/.env` and set `EXPO_PUBLIC_API_URL` to your computer's local IP address (e.g., `http://192.168.1.10:8000`).
2. Install dependencies and start Expo:

```bash
cd mobile
npm install
npx expo start
```

3. Scan the QR code with Expo Go on your phone.

## Style Model and Results

The style model was chosen in `notebooks/04_model_secimi_colab.ipynb`. Three candidates were compared on the same validation images (clean, generic photo distortions, and simulated A4 phone photographs): frozen CLIP + MLP head, fine-tuned CLIP + MLP head, and both combined with the earlier ResNet50. The winner was picked by validation accuracy on simulated A4 photographs; the test split was evaluated once afterwards.

- **Final model:** CLIP ViT-L/14 with its last two transformer blocks fine-tuned, plus an MLP head (LayerNorm → Linear 768 → GELU → Dropout 0.4 → Linear 14). No ResNet50 ensemble. Confidence threshold 0.4. About 0.4 s per prediction on CPU.
- **Test split (4,280 images), top-1 / top-3:** clean 0.761 / 0.946 · generic distortions 0.721 / 0.930 · simulated A4 photos 0.684 / 0.917. (Earlier ResNet50: 0.630 / 0.869 on clean images.)
- **Real phone photos of A4 prints (45 photos, 34 artworks):** DIP off top-1 0.51 / top-3 0.73 · DIP on top-1 0.53 / top-3 0.89.
- **Artwork matching on the same photos (43 indexed A4 photos, top-1 / top-5):** ResNet50 cosine only `0.093 / 0.163` (DIP off) → `0.558 / 0.605` (DIP on); adding SIFT + RANSAC on top-50 CNN candidates reaches **`0.860 / 0.860`** (ORB: `0.837 / 0.860`).
- **Out-of-dataset threshold calibration (43 in-dataset vs. 40 OOD):** CNN cosine `ROC-AUC = 0.624` (`MATCH_THRESHOLD = 0.80` → OOD FPR `5.0%`); SIFT RANSAC inliers `ROC-AUC = 0.969` (`min_inliers = 15` → Precision `97.3%`, Recall `83.7%`, F1 `0.900`, OOD FPR `2.5%`).

Full numbers are in `models/style_results.md` on the shared Drive.

## Current Status & Limitations

- **Implemented:** Shared analysis pipeline (`src/pipeline.py`), DIP preprocessing (`src/preprocess.py`, on by default with per-step toggles), fine-tuned CLIP art style classification (`src/style_model.py`) with a low-confidence warning below `0.4`, classical HSV+LBP+GLCM SVM baseline (`src/classical.py`), ResNet50 feature-based artwork matching (`src/matcher.py`), SIFT/ORB top-50 verification (`src/local_match.py`), threshold tuning utilities (`src/eval_matching.py`), cached dataset metadata lookup (`src/metadata.py`), Gradio web interface (`app.py`), optional FastAPI + Expo mobile app, report skeleton (`docs/report_skeleton.md`), and automated unit tests.
- **Limitations:** On real phone photographs style accuracy (top-1 ≈ 0.53) is clearly lower than on simulated photographs (0.68); the A4 simulation does not capture everything a real camera adds. Artwork matching depends strongly on DIP (especially perspective correction), so DIP is enabled by default. CNN cosine thresholding alone (`MATCH_THRESHOLD = 0.80`) has lower recall than SIFT RANSAC verification (`min_inliers = 15`, F1 `0.900`).

## Team

- **Person 1 — Cihan Kudret Malçok:** data preparation, style classification models (ResNet, CLIP), model selection.
- **Person 2 — Miray Yıldırım:** DIP preprocessing (`src/preprocess.py`).
- **Person 3 — Dilara Kuyar:** classical features, SVM baseline and artwork matching (`src/classical.py`, `src/matcher.py`).
- **Person 4 — İsmail Buğra Akgün:** Gradio application, integration, FastAPI + mobile app.
