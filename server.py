from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
import tempfile, os, subprocess, pathlib

app = FastAPI(title="VoiceIt API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

PRESETS = {
    "Cartoon — playful": "asetrate=44100*1.12,aresample=44100,atempo=0.89,highpass=f=120,lowpass=f=6500",
    "Cartoon — storyteller": "asetrate=44100*1.05,aresample=44100,atempo=0.95,highpass=f=100",
    "Bright & expressive": "asetrate=44100*1.08,aresample=44100,atempo=0.93,highpass=f=150",
    "Deep cinematic": "asetrate=44100*0.88,aresample=44100,atempo=1.14,lowpass=f=4200",
    "Soft & calm": "lowpass=f=5000,volume=0.85",
    "Robot": "aecho=0.8:0.88:60:0.4,chorus=0.5:0.7:50:0.4:0.25:2",
    "Fantasy creature": "asetrate=44100*0.78,aresample=44100,atempo=1.28,aecho=0.8:0.88:80:0.35",
}
@app.get("/")
def home():
    return FileResponse("voiceit_connected.html")
@app.get("/health")
def health():
    return {"ok": True, "service": "VoiceIt"}
@app.get("/v1/presets")
def presets():
    return {"presets": list(PRESETS.keys())}
@app.post("/v1/transform")
async def transform(file: UploadFile = File(...), voice_preset: str = Form(...)):
    if voice_preset not in PRESETS:
        raise HTTPException(400, "Unknown preset")
    suffix = pathlib.Path(file.filename or "audio.wav").suffix or ".wav"
    if suffix.lower() not in {".wav",".mp3",".m4a",".ogg",".webm",".flac"}:
        raise HTTPException(400, "Unsupported audio format")
    content = await file.read()
    if len(content) > 20*1024*1024:
        raise HTTPException(413, "File too large (20 MB max)")
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "input"+suffix)
        out = os.path.join(d, "voiceit_output.wav")
        with open(src,"wb") as f: f.write(content)
        cmd = ["ffmpeg","-y","-i",src,"-vn","-af",PRESETS[voice_preset],"-ar","44100","-ac","1",out]
        try:
            proc = subprocess.run(cmd, capture_output=True, timeout=90)
        except FileNotFoundError:
            raise HTTPException(500, "FFmpeg is missing")
        except subprocess.TimeoutExpired:
            raise HTTPException(504, "Audio processing timed out")
        if proc.returncode != 0:
            raise HTTPException(422, "Could not process this audio file")
        with open(out,"rb") as f:
            audio_bytes=f.read()
    return Response(audio_bytes, media_type="audio/wav",
                    headers={"Content-Disposition":"attachment; filename=voiceit_output.wav"})
