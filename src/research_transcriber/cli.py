"""Developer-friendly command line interface."""
import argparse
import os
import threading
from pathlib import Path

def main():
    p = argparse.ArgumentParser(description="Local research audio transcriber")
    p.add_argument("audio", nargs="?", type=Path, help="Source audio; omit to launch GUI")
    p.add_argument("--output", type=Path, default=Path("output"))
    p.add_argument("--model", choices=["base", "small", "medium", "large-v3"], default="medium")
    p.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    p.add_argument("--offset", type=float, default=0, help="Original timeline offset in seconds")
    p.add_argument("--diarize", action="store_true")
    p.add_argument("--pitch", action="store_true")
    p.add_argument("--hybrid", action="store_true")
    args = p.parse_args()
    if args.audio is None:
        from .gui import main as gui_main
        gui_main(); return
    if not args.audio.is_file() or args.offset < 0:
        p.error("An existing audio file and nonnegative offset are required.")
    if args.pitch and not args.diarize:
        p.error("--pitch requires --diarize")
    from .pipeline import run
    cfg = vars(args).copy()
    cfg.update(audio=str(args.audio), output=str(args.output), token=os.getenv("HF_TOKEN", ""))
    stop = threading.Event()
    try:
        folder = run(cfg, print, lambda x: print(f"Progress: {x:.1f}%"), stop)
        print(f"Outputs: {folder}")
    except KeyboardInterrupt:
        print("Interrupted; restart with the same settings to resume from the last saved checkpoint.")
        raise SystemExit(130)
