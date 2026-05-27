"""
xtts_runner.py - Shared XTTS v2 loader and synthesizer.

Blocks torchcodec and patches transformers BEFORE torch loads, so any script
that imports from this module inherits the fix from voice-clone-notc.py.
"""
import sys

# Block torchcodec BEFORE torch loads (DLL conflict on Windows + torch 2.4.1).
sys.modules['torchcodec'] = None

import torch
import transformers.pytorch_utils as _tpu
if not hasattr(_tpu, 'isin_mps_friendly'):
    _tpu.isin_mps_friendly = lambda e, t: torch.isin(e, t)


def load_xtts():
    """Load XTTS v2. First call downloads ~1.9GB to the TTS cache; cached after."""
    from TTS.api import TTS
    return TTS("tts_models/multilingual/multi-dataset/xtts_v2")


def synthesize(tts, text, speaker_wav, output_path, language="en"):
    """Generate a WAV in the cloned voice. `tts` is a loaded TTS instance."""
    tts.tts_to_file(
        text=text,
        speaker_wav=speaker_wav,
        language=language,
        file_path=output_path,
    )
    return output_path
