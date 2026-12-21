# ArtLens Mobile Application

Primary user interface for ArtLens, built with React Native, Expo, and TypeScript. It communicates with the FastAPI backend (`backend/main.py`) over your local network.

For full project architecture, model weights layout, and the secondary Gradio testing interface, see the root [README.md](../README.md).

## Features

- **Dark Museum-Gallery Interface:** Camera viewfinder with framing guide, photo library upload, and exhibition-label results screen.
- **DIP Processing Controls:** Supports **Automatic** (default), **Full (Experimental)** (applies all DIP steps; may reduce accuracy by altering colors), and **Original** (DIP off) modes, plus a collapsible before-and-after comparison using the actual processed preview returned by FastAPI.
- **Offline Art Movement Library:** Built-in English and Turkish profiles for all 14 WikiArt styles (`src/contents/style_knowledge.json`), accessible offline from any of the top-3 predicted movements.
- **Local Analysis History:** Persists up to 100 completed analyses locally via `expo-file-system` without storing full photographs or base64 image previews, with individual deletion and Clear All.

## Setup and Running

1. Start the FastAPI backend from the repository root with the V3 SigLIP model selected (Windows PowerShell):

   ```powershell
   .\.venv\Scripts\Activate.ps1
   $env:ARTLENS_STYLE_MODEL_DIR="models\v3_siglip"
   python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
   ```

2. Copy `.env.example` to `.env` in this directory and set `EXPO_PUBLIC_API_URL` to your computer's LAN IP address (for example, `http://192.168.1.10:8000`).

3. Install dependencies and start Expo:

   ```powershell
   npm install
   npx expo start
   ```

4. Scan the QR code with Expo Go on your phone.

## TypeScript Check

```powershell
npx tsc --noEmit
```
