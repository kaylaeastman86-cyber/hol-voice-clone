# HOL Voice Clone — Claude Code Brief

## Goal
Fix the Coqui XTTS v2 voice cloning setup so it runs on Kayla's Windows machine.
Once working, auto-narrate all HOL product demo videos using Kayla's cloned voice.
FREE, local, no API costs.

## Files in this repo
- `voice-clone-notc.py` — main script (run this)
- `run-voice-clone.bat` — double-click to run the script in a terminal
- `BRIEF.md` — this file

## Paths on Kayla's machine
- Voice reference: `C:\Users\kayla\OneDrive\Claude Folder For Agent\voice-samples\kayla-voice-reference.mp3`
- Script: `C:\Users\kayla\OneDrive\Claude Folder For Agent\voice-samples\voice-clone-notc.py`
- Output WAV: `C:\Users\kayla\OneDrive\Claude Folder For Agent\voice-samples\kayla-voice-clone-test.wav`
- Log: `C:\Users\kayla\OneDrive\Claude Folder For Agent\voice-samples\voice-clone-notc-log.txt`
- Python: `C:\Users\kayla\AppData\Local\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\python.exe`

## Current State (2026-05-27)
1. PyTorch 2.4.1 CPU installed (downgraded from 2.12.0 — torchcodec conflicts)
2. `coqui-tts` (community fork) installed — package name is `coqui-tts`, NOT `TTS`
3. Script blocks torchcodec via `sys.modules['torchcodec'] = None` before torch loads
4. Last run: TTS imported OK, XTTS v2 model started loading but session timed out
5. Model may or may not be cached at `C:\Users\kayla\.local\share\tts\` or `C:\Users\kayla\AppData\Local\tts\`

## What Needs to be Done

### Step 1 — Run the script and wait
```
cd "C:\Users\kayla\OneDrive\Claude Folder For Agent\voice-samples"
python voice-clone-notc.py
```
- If model is cached: loads in 30-60 seconds
- If not cached: first download is ~1.9GB, takes 5-15 minutes — WAIT, do not kill

### Step 2 — If TTS import fails with dependency errors
```
pip install --user "tokenizers>=0.22.0" "huggingface-hub>=1.5.0"
```
Then re-run.

### Step 3 — Confirm success
Script prints: `SUCCESS! Saved:` and a WAV file appears at the output path.
Listen to it — should sound like Kayla's voice.

### Step 4 — Build the full pipeline
For every HOL product demo video (.mp4 in HOL Builder/QA Checker/hol-products/):
1. Generate a short voiceover script
2. Use XTTS to synthesize it in Kayla's cloned voice
3. Merge with ffmpeg:
   `ffmpeg -i video.mp4 -i voice.wav -c:v copy -c:a aac -shortest output.mp4`

## Previous Errors & Fixes
- `TTS` package fails to build wheel → use `coqui-tts` fork (already done)
- torch 2.12.0 + torchcodec DLL errors → downgraded to 2.4.1+cpu (already done)
- `tokenizers==0.15.2` too old → upgrade to >=0.22.0 if import fails
- `huggingface-hub==0.36.2` too old → upgrade to >=1.5.0 if import fails
- Script timed out at 300s → needs more time, not a real error
- WSL approach failed → use Windows Python directly, not WSL

## IMPORTANT
- Run with `python`, NOT `pythonw` (need to see terminal output)
- Do not hardcode session paths — use the Windows paths above
- The voice reference MP3 is 2.3MB and already on Kayla's machine
