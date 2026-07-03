# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A two-file affiliate marketing content generator powered by Google Gemini AI:

- **`index.html`** — Single-page web app ("CloserEngine ULTRA") that generates SEO blog posts or short-form video scripts for Amazon affiliate products using Gemini 2.5 Flash (text) and Imagen 4.0 (hero images). No build step required — open directly in a browser.
- **`apy.py`** — Python diagnostic tool for verifying Gemini API connectivity, listing available models, and testing content generation with exponential backoff.

## Environment Setup

Requires a Google API key with Gemini access:

```bash
export GOOGLE_API_KEY='your_api_key_here'
```

## Running the Python Diagnostic

```bash
# Activate venv first
source venv/bin/activate

# Run the diagnostic
python apy.py
```

## Running the Web App

```bash
source venv/bin/activate
python apy.py
```

Then open `http://localhost:8000` in a browser. The server reads `GOOGLE_API_KEY` from the environment and proxies all Gemini API calls — the key is never exposed to the browser.

## Architecture

### `index.html` — Frontend SPA

All dependencies loaded from CDN (Tailwind CSS with Typography plugin, Chart.js, Google Fonts — no local node_modules).

**Content generation flow:**
1. User inputs: product name, affiliate ID (`yourtag-20`), Amazon URL
2. Mode toggle: "Blog" (SEO article) or "Video" (TikTok/Reels script)
3. On "Execute Engine": calls `fetchGemini()` → Gemini 2.5 Flash with `responseMimeType: "application/json"` and a strict response schema returning `{ content: string, image_prompt: string }`
4. Calls `generateImage()` → Imagen 4.0 API with the returned prompt
5. `renderOutput()` injects the HTML content and base64 image into the preview canvas

Key functions: `fetchGemini()` (5-retry exponential backoff), `generateImage()`, `renderOutput()`, `addLog()`.

### `apy.py` — Proxy Server

Uses only Python stdlib (`http.server`, `urllib`). Serves `index.html` on `GET /` and proxies two endpoints:
- `POST /api/generate` → Gemini `generateContent` (model passed in request body)
- `POST /api/image` → Imagen `predict`

The `GOOGLE_API_KEY` is appended server-side to each upstream URL and never sent to the browser.
