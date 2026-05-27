# hol-voice-clone

Voice cloning for House of Lushella demo videos using Coqui XTTS v2 (free, local, no API).

## Files

- `voice-clone-notc.py` — Main test script: blocks torchcodec, loads XTTS v2, generates one WAV in Kayla's voice
- `run-voice-clone.bat` — Double-click runner for the test script
- `xtts_runner.py` — Shared module: torchcodec block + XTTS load/synthesize helpers
- `batch_narrate.py` — Step 4: narrates every `.mp4` in a directory using a per-video `.txt` script and ffmpeg-merges the audio onto the video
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

## Quick Start

```
cd "C:\Users\kayla\OneDrive\Claude Folder For Agent\voice-samples"
python voice-clone-notc.py
```

Wait 5-15 min first run. If import fails: `pip install --user "tokenizers>=0.22.0" "huggingface-hub>=1.5.0"`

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
