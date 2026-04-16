#!/usr/bin/env python3
import argparse
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the first-pass long-video to short-video pipeline."
    )
    parser.add_argument("input_video", help="Source long video path")
    parser.add_argument(
        "--project-dir",
        default="output",
        help="Directory for generated transcript, suggestions, and clips",
    )
    parser.add_argument(
        "--model",
        default="tiny.en",
        help="Whisper model used for transcription",
    )
    parser.add_argument(
        "--language",
        default=None,
        help="Optional language code for transcription",
    )
    parser.add_argument(
        "--suggest-top-k",
        type=int,
        default=12,
        help="How many clip suggestions to keep",
    )
    parser.add_argument(
        "--export-limit",
        type=int,
        default=6,
        help="How many source clips to export from suggestions",
    )
    parser.add_argument(
        "--min-seconds",
        type=float,
        default=45.0,
        help="Minimum suggested clip length",
    )
    parser.add_argument(
        "--max-seconds",
        type=float,
        default=175.0,
        help="Maximum suggested clip length",
    )
    parser.add_argument(
        "--skip-transcribe",
        action="store_true",
        help="Skip transcript generation if transcript.json already exists",
    )
    parser.add_argument(
        "--skip-suggest",
        action="store_true",
        help="Skip suggestion generation if clip_suggestions.json already exists",
    )
    parser.add_argument(
        "--skip-export",
        action="store_true",
        help="Skip source clip export",
    )
    return parser.parse_args()


def run(cmd: list[str]) -> None:
    print("Running:", " ".join(f'"{part}"' if " " in part else part for part in cmd))
    subprocess.run(cmd, check=True)


def main() -> int:
    args = parse_args()
    project_dir = Path(args.project_dir).resolve()
    project_dir.mkdir(parents=True, exist_ok=True)

    transcript_path = project_dir / "transcript.json"
    suggestions_path = project_dir / "clip_suggestions.json"
    clips_dir = project_dir / "clips"

    if not args.skip_transcribe:
        transcribe_cmd = [
            sys.executable,
            str(ROOT / "transcribe_video.py"),
            str(Path(args.input_video).resolve()),
            "--output",
            str(transcript_path),
            "--model",
            args.model,
        ]
        if args.language:
            transcribe_cmd.extend(["--language", args.language])
        run(transcribe_cmd)

    if not args.skip_suggest:
        suggest_cmd = [
            sys.executable,
            str(ROOT / "suggest_clips.py"),
            str(transcript_path),
            "--output",
            str(suggestions_path),
            "--min-seconds",
            str(args.min_seconds),
            "--max-seconds",
            str(args.max_seconds),
            "--top-k",
            str(args.suggest_top_k),
        ]
        run(suggest_cmd)

    if not args.skip_export:
        export_cmd = [
            sys.executable,
            str(ROOT / "export_clips.py"),
            str(Path(args.input_video).resolve()),
            str(suggestions_path),
            "--output-dir",
            str(clips_dir),
            "--limit",
            str(args.export_limit),
        ]
        run(export_cmd)

    print(f"Project output ready at {project_dir}")
    print(f"Transcript: {transcript_path}")
    print(f"Suggestions: {suggestions_path}")
    print(f"Clips: {clips_dir}")
    print("Next step: curate the suggestions into curated_clips.json and run render_optimized_shorts.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
