"""
batch_narrate.py - Narrate every .mp4 in a directory with Kayla's cloned voice.

For each <video>.mp4 in --videos-dir, reads <video>.txt (same basename) as the
narration script, synthesizes with XTTS v2, and merges the audio onto the video
with ffmpeg. Output goes to --output-dir as <video>-narrated.mp4.

Videos without a matching .txt file are skipped.

Example (Windows):
    python batch_narrate.py ^
        --videos-dir "C:\\Users\\kayla\\OneDrive\\HOL Builder\\hol-products" ^
        --speaker   "C:\\Users\\kayla\\OneDrive\\Claude Folder For Agent\\voice-samples\\kayla-voice-reference.mp3" ^
        --output-dir "C:\\Users\\kayla\\OneDrive\\HOL Builder\\hol-products-narrated"
"""
import argparse
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from xtts_runner import load_xtts, synthesize


def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)


def merge_audio(video_path, audio_path, output_path):
    cmd = [
        "ffmpeg", "-y",
        "-i", str(video_path),
        "-i", str(audio_path),
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        str(output_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed (exit {result.returncode}): {result.stderr[-500:]}")


def main():
    p = argparse.ArgumentParser(description="Batch narrate HOL demo videos in Kayla's cloned voice.")
    p.add_argument("--videos-dir", required=True, help="Directory containing .mp4 files")
    p.add_argument("--speaker", required=True, help="Reference voice .mp3 or .wav")
    p.add_argument("--output-dir", required=True, help="Where to write narrated .mp4 files")
    p.add_argument("--scripts-dir", default=None,
                   help="Directory with .txt narration files (defaults to --videos-dir)")
    p.add_argument("--language", default="en")
    args = p.parse_args()

    videos_dir = Path(args.videos_dir)
    scripts_dir = Path(args.scripts_dir) if args.scripts_dir else videos_dir
    output_dir = Path(args.output_dir)
    speaker = Path(args.speaker)

    if not videos_dir.is_dir():
        log(f"ERROR: videos-dir not found: {videos_dir}")
        sys.exit(1)
    if not speaker.exists():
        log(f"ERROR: speaker reference not found: {speaker}")
        sys.exit(1)

    output_dir.mkdir(parents=True, exist_ok=True)

    videos = sorted(videos_dir.glob("*.mp4"))
    if not videos:
        log(f"No .mp4 files in {videos_dir}")
        sys.exit(1)

    log(f"Found {len(videos)} video(s). Loading XTTS v2 (first run downloads ~1.9GB)...")
    tts = load_xtts()
    log("Model ready.")

    done, skipped, failed = [], [], []
    for video in videos:
        script_file = scripts_dir / f"{video.stem}.txt"
        if not script_file.exists():
            log(f"SKIP {video.name}: no {script_file.name}")
            skipped.append(video.name)
            continue

        text = script_file.read_text(encoding="utf-8").strip()
        if not text:
            log(f"SKIP {video.name}: {script_file.name} is empty")
            skipped.append(video.name)
            continue

        wav_path = output_dir / f"{video.stem}.wav"
        out_path = output_dir / f"{video.stem}-narrated.mp4"

        try:
            log(f"NARRATE {video.name} ({len(text)} chars)")
            synthesize(tts, text, str(speaker), str(wav_path), language=args.language)
            log(f"  audio  -> {wav_path.name}")
            merge_audio(video, wav_path, out_path)
            log(f"  merged -> {out_path.name}")
            done.append(video.name)
        except Exception as e:
            log(f"FAILED {video.name}: {e}")
            failed.append(video.name)

    log("=" * 40)
    log(f"Done: {len(done)}  Skipped: {len(skipped)}  Failed: {len(failed)}")
    if failed:
        sys.exit(2)


if __name__ == "__main__":
    main()
