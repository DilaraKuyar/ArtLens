# ArtLens Mobile Application (Optional)

This directory contains the optional Expo React Native mobile client for ArtLens. It connects to the FastAPI backend (`backend/main.py`), which wraps the shared analysis pipeline (`src/pipeline.py`).

For the main Gradio web application and full project setup, see the root [README.md](../README.md).

## Setup and Running

1. Start the FastAPI backend from the repository root:

   ```bash
   python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
   ```

2. Copy `.env.example` to `.env` in this directory and set `EXPO_PUBLIC_API_URL` to your computer's local IP address (for example, `http://192.168.1.10:8000`).

3. Install dependencies and start Expo:

   ```bash
   npm install
   npx expo start
   ```

4. Scan the QR code using Expo Go on your phone.
