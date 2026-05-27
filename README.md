# HOL Voice

Voice cloning for House of Lushella demo videos using Coqui XTTS v2 (free, local, no API).

Three entry points:
- **Web app** (`app.py`) — upload a voice, paste a script, optionally attach a video, get back narrated audio/video. Opens in your browser at `http://localhost:8000`.
- **CLI batch** (`batch_narrate.py`) — narrate every `.mp4` in a folder using per-video `.txt` scripts.
- **Single test** (`voice-clone-notc.py`) — quick smoke test of the XTTS install.

## Files

- `app.py` — FastAPI web app (HOL Voice). Run with `python app.py`, open `http://localhost:8000`
- `static/` — single-page UI (HTML + JS + CSS, no build step)
- `run-hol-voice.bat` — Double-click launcher for the web app
- `voice-clone-notc.py` — Single-shot test script
- `run-voice-clone.bat` — Double-click runner for the test script
- `xtts_runner.py` — Shared module: torchcodec block + XTTS load/synthesize helpers
- `batch_narrate.py` — Narrates every `.mp4` in a directory using a per-video `.txt` script and ffmpeg-merges the audio onto the video
- `requirements.txt` — Web app extras (FastAPI, uvicorn, python-multipart)
- `BRIEF.md` — Full project brief with current state and next steps for Claude Code

## Paths on Kayla's machine

- Voice reference: `C:\Users\kayla\OneDrive\Claude Folder For Agent\voice-samples\kayla-voice-reference.mp3`
- Scripts: `C:\Users\kayla\OneDrive\Claude Folder For Agent\voice-samples\`
- Output WAV: `C:\Users\kayla\OneDrive\Claude Folder For Agent\voice-samples\kayla-voice-clone-test.wav`
- Log: `C:\Users\kayla\OneDrive\Claude Folder For Agent\voice-samples\voice-clone-notc-log.txt`

## Current State (2026-05-25)

- PyTorch 2.4.1 CPU installed (downgraded from 2.12.0)
- `coqui-tts` fork installed
- torchcodec uninstalled
- Last run: TTS imported OK, XTTS v2 model started loading, session ended before finish
- Model may not be cached yet (~1.9GB download needed)

## Quick start — Web app

```
pip install -r requirements.txt
python app.py
```

Opens `http://localhost:8000` in your browser. First synthesis takes 30-60s while the XTTS model loads; subsequent requests reuse the loaded model.

## Quick start — Single test

```
cd "C:\Users\kayla\OneDrive\Claude Folder For Agent\voice-samples"
python voice-clone-notc.py
```

Wait 5-15 min first run (model download). If import fails: `pip install --user "tokenizers>=0.22.0" "huggingface-hub>=1.5.0"`

See BRIEF.md for full details.

## Step 4 — Batch narrate demo videos

Once the test WAV sounds right, narrate a folder of demo videos. Put a `.txt` file
next to each `.mp4` with the narration script (e.g. `lash-lift-demo.mp4` +
`lash-lift-demo.txt`). Videos without a matching `.txt` are skipped.

```
python batch_narrate.py ^
  --videos-dir "C:\Users\kayla\OneDrive\HOL Builder\hol-products" ^
  --speaker   "C:\Users\kayla\OneDrive\Claude Folder For Agent\voice-samples\kayla-voice-reference.mp3" ^
  --output-dir "C:\Users\kayla\OneDrive\HOL Builder\hol-products-narrated"
```

Requires `ffmpeg` on PATH. Output files: `<video>-narrated.mp4` plus the
intermediate `<video>.wav` in `--output-dir`.
