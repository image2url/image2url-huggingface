---
title: Image2URL
emoji: 🌍
colorFrom: indigo
colorTo: gray
sdk: gradio
sdk_version: 4.44.0
app_file: app.py
pinned: false
license: mit
short_description: Image to URL converter powered by image2url.com
---

# Image2URL on Hugging Face

A lightweight Gradio Space for the Image2URL service. Upload an image (JPG/PNG/GIF/WebP <=2 MB) and get a permanent CDN URL plus copy-ready Markdown/HTML/BBCode snippets. The Space calls the public `https://www.image2url.com/api/upload` endpoint, so no extra credentials are needed.

## How it works
- Client-side checks for size/type, then streams the file to the Image2URL upload API.
- API responds with a permanent URL (Cloudflare R2 backed) and metadata.
- UI shows a live preview and provides shareable snippets (URL, Markdown, HTML, BBCode).

## Run locally
```bash
cd dev/image2url-huggingface
python -m venv .venv && .\.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
The Gradio demo will start at `http://127.0.0.1:7860`.

## Configuration (optional)
- `IMAGE2URL_API_URL`: override the upload endpoint (default `https://www.image2url.com/api/upload`).
- `IMAGE2URL_API_TIMEOUT`: request timeout in seconds (default `20`).
- `IMAGE2URL_USER_AGENT`: custom User-Agent header.

Set these as Space secrets/variables on Hugging Face if you self-host the API.

## Notes & limits
- Max file size: 2 MB (enforced client-side and by the API).
- Supported: common image formats (JPG/PNG/GIF/WebP, etc.).
- The service is public; avoid uploading sensitive content. For private buckets, point `IMAGE2URL_API_URL` to your own deployment.
