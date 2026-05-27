"""
voice-clone-notc.py - Coqui XTTS v2 voice cloning script
Blocks torchcodec BEFORE torch loads.
"""
import site, sys, os
from datetime import datetime

LOG = r'C:\Users\kayla\OneDrive\Claude Folder For Agent\voice-samples\voice-clone-notc-log.txt'

def log(msg):
    ts = datetime.now().strftime('%H:%M:%S')
    line = f"[{ts}] {msg}"
    print(line)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')

log("=== Voice Clone (no torchcodec) ===")

sp = site.getusersitepackages()
if sp not in sys.path:
    sys.path.insert(0, sp)

# KEY FIX: Block torchcodec BEFORE importing torch
sys.modules['torchcodec'] = None

import torch
import transformers.pytorch_utils as _tpu
if not hasattr(_tpu, 'isin_mps_friendly'):
    _tpu.isin_mps_friendly = lambda e, t: torch.isin(e, t)

log("Importing TTS...")
try:
    from TTS.api import TTS
    log("  TTS import OK")
except Exception as e:
    log(f"  TTS import FAILED: {e}")
    sys.exit(1)

log("Loading XTTS v2 model (may take 5-15 min on first run)...")
try:
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
    log("  Model loaded!")
except Exception as e:
    log(f"  Model load FAILED: {e}")
    import traceback
    log(traceback.format_exc()[:1000])
    sys.exit(1)

voice_ref = r"C:\Users\kayla\OneDrive\Claude Folder For Agent\voice-samples\kayla-voice-reference.mp3"
output_wav = r"C:\Users\kayla\OneDrive\Claude Folder For Agent\voice-samples\kayla-voice-clone-test.wav"

if not os.path.exists(voice_ref):
    log(f"ERROR: voice ref not found: {voice_ref}")
    sys.exit(1)

log("Generating voice clone...")
try:
    tts.tts_to_file(
        text="Hey, this is a test of the House of Lushella voice clone. If you're hearing this in my voice, everything is working perfectly!",
        speaker_wav=voice_ref,
        language="en",
        file_path=output_wav,
    )
    log(f"SUCCESS! Saved: {output_wav}")
except Exception as e:
    log(f"Voice gen FAILED: {e}")
    import traceback
    log(traceback.format_exc()[:2000])

log("=== DONE ===")
