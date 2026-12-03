# Day 1 — Mobile Application and Backend Integration

> **Historical Note:** This document records Day 1 development before the project was restructured around the shared `src/pipeline.py` pipeline and Gradio (`app.py`). See the root [README.md](../README.md) for current architecture and setup instructions.

## Overview

Day 1 focused on establishing the repository structure, setting up the backend and mobile development environments, and building a working end-to-end prototype connecting the React Native mobile application to the FastAPI backend using mock analysis responses.

## Completed Work

### 1. Repository and Environment Setup
- Organized the project into dedicated directories (`backend/`, `mobile/`, `data/`, `models/`, `notebooks/`, and `docs/`).
- Configured a Python 3.11 virtual environment (`.venv`) and installed FastAPI, Uvicorn, and `python-multipart` in `backend/requirements.txt`.

### 2. FastAPI Backend (`backend/main.py`)
- Implemented `GET /health` to verify server availability.
- Implemented `POST /api/analyze` accepting a multipart image upload under the `file` field and returning a structured mock JSON response (`mock: true`) containing sample art style predictions, artist predictions, and an artwork match object.

### 3. Mobile Application (`mobile/`)
- Configured Stack navigation in `mobile/src/app/_layout.tsx`.
- Built the home screen in `mobile/src/app/index.tsx` with:
  - **Gallery Image Selection:** Integrated `expo-image-picker` to select images from the device photo library.
  - **Camera Capture:** Integrated `expo-camera` (`CameraView` and `useCameraPermissions`) with runtime permission handling, rear-camera full-screen preview, a rectangular framing guide, capture readiness checks, duplicate-capture protection, and clean unmounting on close.
  - **Image Preview:** Displayed the selected or captured image above the action buttons.
  - **Upload & Loading States:** Added an "Analyze Artwork" button (shown only when an image is available) with an `ActivityIndicator`, disabled state during requests, and user-facing error alerts.
- Created the API client in `mobile/src/services/api.ts` to send multipart `POST /api/analyze` requests and parse typed `AnalyzeResponse` JSON.
- Built the dedicated results screen in `mobile/src/app/result.tsx` using Expo Router parameters, displaying:
  - The selected/captured image.
  - A clear "Mock Analysis" badge when `mock: true`.
  - Art style, artist, and artwork match cards with percentage formatting and confidence/similarity progress bars.
  - Graceful handling for missing matches or invalid navigation parameters.
  - Back navigation and an "Analyze Another Artwork" button.
- Performed final code cleanup by removing temporary debug logs, removing unused template files, and verifying TypeScript compilation.

## Technical Issues and Solutions

1. **Uvicorn Reload Scanning Unnecessary Directories**
   - *Issue:* Running `uvicorn --reload` from the project root watched unrelated folders such as `mobile/node_modules` and `.venv`.
   - *Solution:* Scoped reloading explicitly to the backend directory using `--reload-dir backend`.

2. **Mobile-to-Backend Network Connectivity**
   - *Issue:* Reaching the local FastAPI server from a physical iPhone required binding to the local network interface rather than `localhost`.
   - *Solution:* Bound Uvicorn to `--host 0.0.0.0` and configured `API_BASE_URL` in `mobile/src/services/api.ts` with the host machine's local IP address.

3. **`Unsupported FormDataPart implementation` Error on Expo SDK 58**
   - *Issue:* Appending a React Native `{ uri, name, type }` object to `FormData` failed at runtime in `expo/build/winter/fetch/convertFormData.js`.
   - *Solution:* Switched to `File` from `expo-file-system` and `fetch` from `expo/fetch`, creating `new File(imageUri)` and appending it directly to `FormData` under the `file` field without manually setting a `Content-Type` header.

4. **Temporary Debugging Code Cleanup**
   - *Issue:* Temporary `[API Debug]` logs and a pre-upload `/health` check were added during connectivity troubleshooting.
   - *Solution:* Removed the temporary logs and pre-upload `/health` call from `mobile/src/services/api.ts` and `mobile/src/app/index.tsx` once uploads were confirmed working, while preserving the backend `/health` endpoint.

5. **Unused Expo Template Tab Component TypeScript Error (`TS2322`)**
   - *Issue:* Running `tsc --noEmit` reported a `ref` type mismatch in `mobile/src/components/app-tabs.web.tsx` from the default Expo starter template.
   - *Solution:* Verified that `app-tabs.tsx` and `app-tabs.web.tsx` were no longer referenced after switching to Stack navigation, and removed both unused files.

## Testing and Verification

Manual end-to-end testing was performed on a physical iPhone using Expo Go:
- Verified gallery image selection and image preview.
- Verified camera permission prompts, rear camera preview, framing guide, and photo capture.
- Verified backend connectivity over the local network (`/health` and `/api/analyze`).
- Verified multipart image upload from both gallery and camera images.
- Verified navigation to the results screen and rendering of mock style, artist, and artwork match data.
- Verified error alert handling when the backend is unreachable.
- Ran full TypeScript type checking (`tsc --noEmit -p mobile/tsconfig.json`), which exited with code 0 and zero errors.

## Day 1 Outcome

A functional end-to-end mobile-to-backend prototype is complete. The mobile application captures or selects artwork images, uploads them reliably to the FastAPI backend, and displays structured analysis results using mock backend responses.

## Next Steps

Once the image processing and machine learning modules are completed by the rest of the team, the mock response in `backend/main.py` will be replaced by:
- Image preprocessing.
- Art style classification inference.
- Artist prediction inference.
- Feature-based artwork matching.
