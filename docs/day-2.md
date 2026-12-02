# Day 2 — Metadata and Model Integration Infrastructure

## Overview

Day 2 focused on modularizing the FastAPI backend, building artwork metadata loading and lookup support, preparing a mock model pipeline for future machine learning integration, extending the mobile results screen to display matched artwork metadata and no-match states, and adding automated backend unit tests.

## Completed Tasks

### 1. Backend Modularization & Separation of Concerns
- Created `backend/src/__init__.py` and moved analysis logic out of `backend/main.py` into `backend/src/analysis.py`.
- Kept FastAPI routing (`GET /health`, `POST /api/analyze`) in `backend/main.py`, which now reads uploaded image bytes and delegates processing to `analyze_artwork(image_bytes, filename)`.
- *Purpose:* Keeps API routing clean and makes it straightforward to swap mock functions for real models without changing endpoint code.

### 2. Sample Artwork Metadata Fixture (`backend/fixtures/sample_metadata.csv`)
- Created a UTF-8 CSV fixture with columns `id,title,artist,style,genre,year` containing 5 well-known artworks (starting with *The Starry Night* at ID `0` and leaving `year` empty on ID `4` for edge-case testing).
- *Purpose:* Provides temporary local test data to verify metadata lookup and missing-field handling before the real dataset metadata is integrated. Sample IDs are temporary and do not correspond to WikiArt dataset indices.

### 3. Metadata Loading & Lookup (`backend/src/metadata.py`)
- Implemented `load_metadata()` and `get_artwork_metadata(artwork_id: int)` using Python's built-in `csv` and `pathlib` modules.
- Resolved the fixture path relative to `metadata.py` rather than the current working directory.
- Converted empty optional fields (such as `year`) to `None`, returned `None` for unknown IDs, and raised clear `FileNotFoundError` / `ValueError` exceptions for missing or malformed CSV files.
- *Purpose:* Provides reliable, tested metadata lookup with safe edge-case handling.

### 4. Temporary Mock Model Functions (`backend/src/mock_models.py`)
- Implemented placeholder functions `preprocess(img, steps=None)`, `predict_style(img)`, `predict_artist(img)`, and `find_match(img)`.
- Documented the future shared image contract (RGB `uint8` NumPy array with shape `(H, W, 3)`).
- *Purpose:* Defines the pipeline interface so backend and mobile integration can be completed before real models are trained and integrated.

### 5. Analysis Pipeline & Metadata Integration (`backend/src/analysis.py`)
- Wired `analyze_artwork()` to call `preprocess()` → `predict_style()` → `predict_artist()` → `find_match()` in sequence.
- Removed the hardcoded artwork title and used `get_artwork_metadata(match_id)` to populate the extended `match` object (`found`, `id`, `title`, `artist`, `style`, `genre`, `year`, `similarity`).
- Handled `None` or unknown artwork IDs safely by returning `match.found: false` with `None` fields while preserving predicted `styles`, predicted `artists`, and `mock: true`.
- *Purpose:* Connects matching output to artwork metadata while keeping model predictions separate from matched artwork metadata.

### 6. Extended Mobile Artwork Card & No-Match Handling (`mobile/src/services/api.ts`, `mobile/src/app/result.tsx`)
- Extended the `ArtworkMatch` TypeScript interface with optional/nullable metadata fields (`id`, `title`, `artist`, `style`, `genre`, `year`, `similarity`).
- Updated the **Artwork Match** card on the results screen to display title, artist, style, genre, year, and similarity percentage directly from the backend response while hiding any missing optional fields.
- Kept predicted **Art Style** and **Artist** cards separate from matched artwork metadata.
- Updated the no-match state to display a clear **"No Match Found"** message while hiding unavailable metadata/similarity and continuing to show style/artist predictions and the **Mock Analysis** badge.
- *Purpose:* Prepares the mobile UI for real metadata and real no-match responses without breaking existing functionality.

### 7. Environment-Based Mock Matching Modes
Added the temporary `ARTLENS_MOCK_MATCH_MODE` environment variable in `backend/src/mock_models.py` for manual testing (not real matching logic):
- `found` *(default)*: Returns sample artwork ID `0` (*The Starry Night*) with similarity `0.95`.
- `not_found`: Returns `(None, None)` to test the no-match scenario.
- `missing_year`: Returns sample artwork ID `4` (*The Great Wave off Kanagawa*, `year: None`) with similarity `0.88`.

PowerShell commands to test each mode and restore the default behavior:

```powershell
# Test "found" mode (default)
$env:ARTLENS_MOCK_MATCH_MODE = "found"
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload --reload-dir backend

# Test "not_found" mode
$env:ARTLENS_MOCK_MATCH_MODE = "not_found"
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload --reload-dir backend

# Test "missing_year" mode
$env:ARTLENS_MOCK_MATCH_MODE = "missing_year"
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload --reload-dir backend

# Restore default behavior
Remove-Item Env:ARTLENS_MOCK_MATCH_MODE -ErrorAction SilentlyContinue
```

### 8. Automated Backend Unit Tests (`backend/tests/`)
- Created `backend/tests/test_metadata.py` (6 tests) covering record loading, valid/unknown IDs, missing year, missing file, and invalid CSV structure.
- Created `backend/tests/test_analysis.py` (6 tests) covering successful match, no-match preserving predictions, unknown ID, missing metadata fields, response structure & `mock: true` flag, and pipeline execution order.
- *Purpose:* Provides fast, repeatable regression checks for the backend metadata and analysis pipeline.

## Testing Results

- **Metadata unit tests (`test_metadata.py`):** 6/6 passed.
- **Analysis pipeline unit tests (`test_analysis.py`):** 6/6 passed.
- **Total automated backend tests:** 12 passed, 0 failed (`python -m unittest discover -s backend/tests -v`).
- **Mobile TypeScript type check:** 0 errors (`tsc --noEmit -p mobile/tsconfig.json`).
- **Physical iPhone manual testing:**
  - All three mock matching modes (`found`, `not_found`, `missing_year`) passed.
  - End-to-end camera, gallery, upload, and results navigation flows passed.
  - Backend failure and recovery scenarios passed.

## Day 2 Outcome

The backend modularization, metadata lookup, mock model pipeline, extended mobile results UI, and automated backend test suite are all functional and verified. Actual image processing and machine learning models have not been integrated yet; the API currently runs with mock model functions and temporary sample metadata.

## Next Steps

- Integrate real image preprocessing.
- Integrate trained art style and artist prediction models.
- Integrate the real artwork matching module.
- Replace the temporary sample metadata CSV with the actual dataset metadata.
- Perform end-to-end integration tests with real model inference.
