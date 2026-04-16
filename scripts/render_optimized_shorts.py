#!/usr/bin/env python3
import argparse
import json
import re
import subprocess
from pathlib import Path

import imageio_ffmpeg


MSYH = "C:/Windows/Fonts/msyh.ttc"
MSYH_BOLD = "C:/Windows/Fonts/msyhbd.ttc"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Render vertical short-form videos with Chinese titles and optional burned subtitles."
    )
    parser.add_argument("input_video", help="Source video path")
    parser.add_argument("transcript", help="Transcript JSON path")
    parser.add_argument("curated", help="Curated clip JSON path")
    parser.add_argument(
        "--output-dir",
        default="optimized_shorts",
        help="Directory for rendered shorts",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=6,
        help="How many curated clips to render",
    )
    parser.add_argument(
        "--start-number",
        type=int,
        default=1,
        help="Starting number for output file prefixes",
    )
    parser.add_argument(
        "--with-subtitles",
        action="store_true",
        help="Burn transcript subtitles into the output",
    )
    return parser.parse_args()


def to_srt_timestamp(seconds: float) -> str:
    total_ms = max(0, int(round(seconds * 1000)))
    hours = total_ms // 3_600_000
    total_ms %= 3_600_000
    minutes = total_ms // 60_000
    total_ms %= 60_000
    secs = total_ms // 1000
    millis = total_ms % 1000
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def sanitize_filename(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9._ -]+", "", value)
    value = re.sub(r"\s+", " ", value).strip()
    return value[:80].rstrip(" .") or "clip"


def build_srt(transcript_segments: list[dict], clip: dict, output_path: Path) -> None:
    clip_start = clip["start"]
    clip_end = clip["end"]
    entries = []
    index = 1

    for seg in transcript_segments:
        if seg["end"] <= clip_start:
            continue
        if seg["start"] >= clip_end:
            break

        start = max(0.0, seg["start"] - clip_start)
        end = min(clip_end, seg["end"]) - clip_start
        text = re.sub(r"\s+", " ", seg["text"]).strip()
        if not text or end - start < 0.4:
            continue
        entries.append(
            f"{index}\n{to_srt_timestamp(start)} --> {to_srt_timestamp(end)}\n{text}\n"
        )
        index += 1

    output_path.write_text("\n".join(entries), encoding="utf-8")


def ffmpeg_escape_text(value: str) -> str:
    value = value.replace("\\", "\\\\")
    value = value.replace(":", "\\:")
    value = value.replace("'", r"\'")
    value = value.replace("%", r"\%")
    value = value.replace(",", r"\,")
    return value


def ffmpeg_escape_path(value: str) -> str:
    value = value.replace("\\", "/")
    value = value.replace(":", "\\:")
    value = value.replace("'", r"\'")
    return value


def render_clip(
    ffmpeg: str,
    input_video: Path,
    clip: dict,
    srt_path: Path,
    output_path: Path,
    with_subtitles: bool,
) -> None:
    headline = ffmpeg_escape_text(clip.get("headline", clip["label"]))
    subheadline = ffmpeg_escape_text(clip.get("subheadline", ""))
    subtitle_path = ffmpeg_escape_path(str(srt_path.resolve()))
    font_regular = ffmpeg_escape_path(MSYH)
    font_bold = ffmpeg_escape_path(MSYH_BOLD)

    title_chain = (
        "drawbox=x=46:y=388:w=988:h=196:color=black@0.32:t=fill,"
        "drawbox=x=46:y=388:w=14:h=196:color=0xF4B400@0.96:t=fill,"
        f"drawtext=fontfile='{font_bold}':text='{headline}':fontcolor=white:fontsize=62:x=88:y=420,"
        f"drawtext=fontfile='{font_regular}':text='{subheadline}':fontcolor=0xF7D774:fontsize=34:x=92:y=500"
    )

    filter_graph = (
        "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,boxblur=18:8[bg];"
        "[0:v]scale=1080:-2:force_original_aspect_ratio=decrease[fg];"
        "[bg][fg]overlay=(W-w)/2:(H-h)/2+120[tmp];"
        f"[tmp]{title_chain}"
    )

    if with_subtitles:
        filter_graph += (
            f",subtitles='{subtitle_path}':force_style='FontName=Microsoft YaHei,FontSize=18,"
            "PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BackColour=&H64000000,"
            "BorderStyle=4,Outline=1,Shadow=0,MarginV=120,Alignment=2'"
        )

    filter_graph += ",setsar=1[v]"

    cmd = [
        ffmpeg,
        "-y",
        "-ss",
        str(clip["start"]),
        "-i",
        str(input_video.resolve()),
        "-t",
        str(clip["duration"]),
        "-filter_complex",
        filter_graph,
        "-map",
        "[v]",
        "-map",
        "0:a:0",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "18",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        str(output_path),
    ]
    subprocess.run(cmd, check=True)


def main() -> int:
    args = parse_args()
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

    transcript = json.loads(Path(args.transcript).read_text(encoding="utf-8"))
    curated = json.loads(Path(args.curated).read_text(encoding="utf-8"))
    transcript_segments = transcript["segments"]

    output_dir = Path(args.output_dir).resolve()
    subtitles_dir = output_dir / "subtitles"
    output_dir.mkdir(parents=True, exist_ok=True)
    subtitles_dir.mkdir(parents=True, exist_ok=True)

    for idx, clip in enumerate(curated["clips"][: args.limit], start=args.start_number):
        stem = f"{idx:02d}_{sanitize_filename(clip['label'])}"
        srt_path = subtitles_dir / f"{stem}.srt"
        output_path = output_dir / f"{stem}_vertical.mp4"
        build_srt(transcript_segments, clip, srt_path)
        render_clip(
            ffmpeg,
            Path(args.input_video),
            clip,
            srt_path,
            output_path,
            args.with_subtitles,
        )
        print(f"Rendered {output_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
