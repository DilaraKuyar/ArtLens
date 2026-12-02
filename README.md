# ArtLens

ArtLens is a university Image Processing group project for recognizing artworks from photographs. Users can capture an artwork with their phone camera or upload an image from their gallery to identify its art style, likely artist, and closest known artwork match.

## Project Objectives

- **Art Style Classification:** Predict the art movement or style of a given artwork along with confidence scores.
- **Artist Prediction:** Identify the most likely artist(s) associated with the artwork.
- **Artwork Matching:** Match the input image against a reference database of artworks and report similarity scores.

## System Architecture

ArtLens is organized around a client-server architecture:

1. **Mobile Application (`mobile/`):** Built with React Native, Expo, and TypeScript. Handles camera capture, gallery image selection, image preview, multipart upload to the backend, and displaying analysis results.
2. **Python Backend (`backend/`):** Built with FastAPI. Exposes REST endpoints for health checks (`GET /health`) and artwork analysis (`POST /api/analyze`), backed by a modular analysis pipeline (`backend/src/analysis.py`), metadata lookup (`backend/src/metadata.py`), and temporary mock model functions (`backend/src/mock_models.py`).
3. **Image Processing & Machine Learning Pipeline (Planned):** Will replace the mock functions with real image preprocessing, style classification, artist prediction, feature-based artwork matching, and dataset metadata lookup.

## Technology Stack

### Currently Implemented
- **Mobile:** React Native, Expo SDK 58, Expo Router, TypeScript, `expo-camera`, `expo-image-picker`, `expo-file-system`, `expo/fetch`
- **Backend:** Python 3.11, FastAPI, Uvicorn, `python-multipart`

### Planned
- **Image Processing:** OpenCV, Pillow / NumPy preprocessing pipeline
- **Machine Learning & Matching:** Deep learning models for style and artist classification, visual feature extraction and similarity search for artwork matching

## Project Structure

```text
ArtLens/
├── backend/
│   ├── fixtures/
│   │   └── sample_metadata.csv # Temporary sample artwork metadata for testing
│   ├── src/
│   │   ├── __init__.py
│   │   ├── analysis.py         # Analysis pipeline combining predictions & metadata
│   │   ├── metadata.py         # CSV metadata loading and artwork lookup
│   │   └── mock_models.py      # Temporary mock model functions
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_analysis.py    # Analysis pipeline unit tests
│   │   └── test_metadata.py    # Metadata module unit tests
│   ├── main.py                 # FastAPI application and endpoints
│   └── requirements.txt        # Python dependencies
├── data/                       # Datasets and sample artwork files
├── docs/                       # Project documentation and development logs
├── mobile/
│   ├── src/
│   │   ├── app/
│   │   │   ├── _layout.tsx     # Stack navigation layout
│   │   │   ├── index.tsx       # Home screen (camera, gallery, preview, upload)
│   │   │   └── result.tsx      # Analysis results screen
│   │   └── services/
│   │       └── api.ts          # Backend API client
│   └── package.json            # Mobile dependencies and scripts
├── models/                     # Trained model weights (planned)
└── notebooks/                  # Experiments and model training notebooks
```

## Getting Started

### Prerequisites
- Python 3.11
- Node.js and npm
- Expo Go installed on a physical mobile device (or an iOS/Android emulator)

### Backend Setup

From the repository root, create and activate a Python 3.11 virtual environment, install dependencies, and start the FastAPI server:

```bash
# Windows (PowerShell)
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload --reload-dir backend
```

```bash
# macOS / Linux
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload --reload-dir backend
```

Verify the server is running by opening `http://<your-local-ip>:8000/health` in a browser.

### Mobile Application Setup

1. Update `API_BASE_URL` in `mobile/src/services/api.ts` to match your computer's local IP address on the same Wi-Fi network.
2. Install dependencies and start Expo:

```bash
cd mobile
npm install
npx expo start
```

3. Scan the QR code with Expo Go on your phone.

### Running Backend Tests

From the repository root with the Python 3.11 virtual environment activated:

```bash
python -m unittest discover -s backend/tests -v
```

### Local Dataset Files

To test real artwork metadata retrieval, place the team's dataset files (`metadata.csv` and `splits.csv`) in the local `data/` directory. The `data/` directory is excluded in `.gitignore` and must not be committed to Git.

## Current Status & Limitations

- **Implemented:** The end-to-end mobile-to-backend prototype, modular analysis pipeline, sample and real dataset CSV metadata lookup (with field/date normalization and missing-value handling), extended artwork results UI (including no-match and missing-field handling), and automated backend unit tests (16 tests passing) are functional.
- **Current Limitations:** Real artwork metadata is supported, but image preprocessing, trained style/artist classification models, real artwork matching, and similarity scores are still simulated (`"mock": true`). By default, the mock pipeline uses `backend/fixtures/sample_metadata.csv` so sample IDs are not mixed with real dataset indices.
