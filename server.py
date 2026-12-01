import os, shutil, subprocess, tempfile
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse, Response
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="VoiceIt API", version="2.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET","POST"], allow_headers=["*"])
ROOT = Path(__file__).parent
MAX_BYTES = 20 * 1024 * 1024

PRESETS = {
 "bright": "highpass=f=100,lowpass=f=9000,equalizer=f=2500:t=q:w=1:g=2,acompressor=threshold=-18dB:ratio=2",
 "deep": "asetrate=44100*0.88,aresample=44100,atempo=1.136,lowpass=f=4200,equalizer=f=180:t=q:w=1:g=3",
 "soft": "highpass=f=100,lowpass=f=6500,acompressor=threshold=-22dB:ratio=2.5,volume=0.9",
 "robot": "highpass=f=180,lowpass=f=3800,aecho=0.8:0.7:35:0.35,acrusher=bits=10:mix=0.35",
 "fantasy": "asetrate=44100*1.12,aresample=44100,atempo=0.893,aecho=0.8:0.65:70|130:0.25|0.15",
 "storyteller": "highpass=f=90,lowpass=f=7000,equalizer=f=180:t=q:w=1:g=1.5,acompressor=threshold=-20dB:ratio=2",
 "playful": "asetrate=44100*1.07,aresample=44100,atempo=0.935,aecho=0.8:0.5:45:0.18"
}
@app.get("/", response_class=HTMLResponse)
def home():
    return (ROOT / "voiceit_connected.html").read_text(encoding="utf-8")
@app.get("/health")
def health():
    return {"status":"ok","service":"VoiceIt","ffmpeg":shutil.which("ffmpeg") is not None}
@app.get("/v1/presets")
def presets():
    return {"presets":list(PRESETS.keys())}
@app.post("/v1/transform")
async def transform(file: UploadFile = File(...), preset: str = Form("bright")):
    if preset not in PRESETS:
        raise HTTPException(400, "Unknown voice effect.")
    raw = await file.read()
    if not raw:
        raise HTTPException(400, "The uploaded file is empty.")
    if len(raw) > MAX_BYTES:
        raise HTTPException(413, "Audio file exceeds the 20 MB limit.")
    suffix = Path(file.filename or "audio.wav").suffix.lower()
    if suffix not in {".mp3",".wav",".m4a",".ogg",".aac",".flac",".webm"}:
        suffix = ".audio"
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / ("input" + suffix)
        out = Path(td) / "voiceit-output.wav"
        src.write_bytes(raw)
        cmd = ["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(src),"-vn","-af",PRESETS[preset],"-ar","44100","-ac","2","-c:a","pcm_s16le",str(out)]
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        except subprocess.TimeoutExpired:
            raise HTTPException(408, "Audio processing timed out. Try a shorter recording.")
        if proc.returncode != 0 or not out.exists():
            detail = (proc.stderr or "Unsupported or unreadable audio file.")[-700:]
            raise HTTPException(422, "Could not process this audio: " + detail)
        return Response(out.read_bytes(), media_type="audio/wav",
                        headers={"Content-Disposition":'attachment; filename="voiceit-transformed.wav"'})
