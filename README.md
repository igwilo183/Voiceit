# VoiceIt v2

A small FastAPI + FFmpeg audio-effects app with a responsive web UI.

## Deploy on Render
1. Replace the files in your existing GitHub repository with the contents of this folder.
2. Keep `render.yaml` at the repository root.
3. In Render, trigger a new deploy for the existing service (or sync the Blueprint).
4. Check `/health`; it should return `status: ok` and `ffmpeg: true`.

## Local run
Install FFmpeg, then:
```bash
pip install -r requirements.txt
uvicorn server:app --reload
```
Open http://127.0.0.1:8000

## Notes
- Supports audio upload up to 20 MB; output is WAV.
- This version uses FFmpeg audio effects, not AI voice cloning or exact copyrighted character voices.
- Uploaded audio is held in a temporary server directory during processing and removed afterward.
