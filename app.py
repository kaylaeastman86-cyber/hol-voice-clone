"""
HOL Voice - local web app for voice cloning and narration.

Run with:  python app.py
Then open: http://localhost:8000

Uses the same XTTS v2 install set up for voice-clone-notc.py.
The model is lazy-loaded on first synthesis (~30-60s on a warm cache).
"""
import json
import shutil
import subprocess
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from xtts_runner import load_xtts, synthesize


HERE = Path(__file__).parent
DATA_DIR = HERE / "data"
VOICES_DIR = DATA_DIR / "voices"
OUTPUTS_DIR = DATA_DIR / "outputs"
VOICES_INDEX = DATA_DIR / "voices.json"

for d in (DATA_DIR, VOICES_DIR, OUTPUTS_DIR):
    d.mkdir(parents=True, exist_ok=True)
if not VOICES_INDEX.exists():
    VOICES_INDEX.write_text("[]", encoding="utf-8")

ALLOWED_AUDIO = {".mp3", ".wav", ".m4a", ".flac", ".ogg"}
ALLOWED_VIDEO = {".mp4", ".mov", ".mkv", ".webm"}

app = FastAPI(title="HOL Voice")


def load_voices():
    return json.loads(VOICES_INDEX.read_text(encoding="utf-8"))


def save_voices(voices):
    VOICES_INDEX.write_text(json.dumps(voices, indent=2), encoding="utf-8")


_tts = None
def get_tts():
    global _tts
    if _tts is None:
        print("[hol-voice] Loading XTTS v2 (first request only, ~30-60s)...", flush=True)
        _tts = load_xtts()
        print("[hol-voice] Model ready.", flush=True)
    return _tts


@app.get("/api/voices")
def list_voices():
    return load_voices()


@app.post("/api/voices")
async def add_voice(name: str = Form(...), file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_AUDIO:
        raise HTTPException(400, f"Audio must be one of {sorted(ALLOWED_AUDIO)}")
    voice_id = uuid.uuid4().hex[:8]
    dest = VOICES_DIR / f"{voice_id}{suffix}"
    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)
    voices = load_voices()
    voices.append({
        "id": voice_id,
        "name": name.strip() or voice_id,
        "file": dest.name,
        "created": datetime.utcnow().isoformat() + "Z",
    })
    save_voices(voices)
    return {"id": voice_id, "name": voices[-1]["name"]}


@app.delete("/api/voices/{voice_id}")
def delete_voice(voice_id: str):
    voices = load_voices()
    match = next((v for v in voices if v["id"] == voice_id), None)
    if not match:
        raise HTTPException(404, "Voice not found")
    save_voices([v for v in voices if v["id"] != voice_id])
    (VOICES_DIR / match["file"]).unlink(missing_ok=True)
    return {"ok": True}


@app.post("/api/synthesize")
async def do_synthesize(
    voice_id: str = Form(...),
    text: str = Form(...),
    language: str = Form("en"),
    video: UploadFile = File(None),
):
    voices = load_voices()
    match = next((v for v in voices if v["id"] == voice_id), None)
    if not match:
        raise HTTPException(404, "Voice not found")
    if not text.strip():
        raise HTTPException(400, "Text is empty")

    job_id = uuid.uuid4().hex[:8]
    wav_path = OUTPUTS_DIR / f"{job_id}.wav"

    tts = get_tts()
    synthesize(tts, text, str(VOICES_DIR / match["file"]), str(wav_path), language=language)

    if video is None or not video.filename:
        return FileResponse(wav_path, media_type="audio/wav",
                            filename=f"{match['name']}-{job_id}.wav")

    video_suffix = Path(video.filename).suffix.lower()
    if video_suffix not in ALLOWED_VIDEO:
        raise HTTPException(400, f"Video must be one of {sorted(ALLOWED_VIDEO)}")
    video_path = OUTPUTS_DIR / f"{job_id}-input{video_suffix}"
    with video_path.open("wb") as f:
        shutil.copyfileobj(video.file, f)
    out_path = OUTPUTS_DIR / f"{job_id}-narrated.mp4"
    cmd = ["ffmpeg", "-y", "-i", str(video_path), "-i", str(wav_path),
           "-c:v", "copy", "-c:a", "aac", "-shortest", str(out_path)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise HTTPException(500, f"ffmpeg failed: {result.stderr[-300:]}")
    return FileResponse(out_path, media_type="video/mp4",
                        filename=f"{match['name']}-{job_id}.mp4")


app.mount("/", StaticFiles(directory=HERE / "static", html=True), name="static")


if __name__ == "__main__":
    import threading
    import time
    import webbrowser
    import uvicorn

    def _open_browser():
        time.sleep(1.5)
        webbrowser.open("http://localhost:8000")
    threading.Thread(target=_open_browser, daemon=True).start()
    uvicorn.run(app, host="127.0.0.1", port=8000)
