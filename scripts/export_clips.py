#!/usr/bin/env python3
import argparse
import json
import re
import subprocess
from pathlib import Path

import imageio_ffmpeg


def safe_name(text: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._ -]+", "", text)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:80].rstrip(" .") or "clip"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export clip ranges from a suggestions JSON file."
    )
    parser.add_argument("input_video", help="Source video path")
    parser.add_argument("suggestions", help="Clip suggestions JSON path")
    parser.add_argument(
        "--output-dir",
        default="clips",
        help="Directory where clipped videos will be written",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=5,
        help="Number of top suggestions to export",
    )
    parser.add_argument(
        "--crf",
        type=int,
        default=18,
        help="CRF value for x264 encoding",
    )
    parser.add_argument(
        "--preset",
        default="fast",
        help="x264 preset",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    suggestions = json.loads(Path(args.suggestions).read_text(encoding="utf-8"))
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    for idx, clip in enumerate(suggestions["clips"][: args.limit], start=1):
        start = clip["start"]
        duration = clip["duration"]
        preferred_name = clip.get("label") or clip["text"].split(".")[0][:60]
        title = safe_name(preferred_name)
        out_path = output_dir / f"{idx:02d}_{title}.mp4"
        cmd = [
            ffmpeg,
            "-y",
            "-ss",
            str(start),
            "-i",
            str(Path(args.input_video).resolve()),
            "-t",
            str(duration),
            "-c:v",
            "libx264",
            "-preset",
            args.preset,
            "-crf",
            str(args.crf),
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(out_path),
        ]
        subprocess.run(cmd, check=True)
        print(f"Exported {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
