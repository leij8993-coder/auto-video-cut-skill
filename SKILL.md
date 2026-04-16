---
name: douyin-video-pipeline
description: Turn a long interview, podcast, or speech video into multiple Douyin-ready short clips. Use when a user has a local long-form video and wants transcript generation, candidate clip discovery, batch clipping, and clean 9:16 packaging with Chinese title overlays that stay clear of the main video area.
---

# Douyin Video Pipeline

Use the bundled scripts instead of rebuilding the workflow each time. The project supports a practical first-pass pipeline:

1. Transcribe a long video with `faster-whisper`
2. Score and suggest short clips from the transcript
3. Export those clips
4. Render clean `1080x1920` versions with Chinese headline overlays

## Quick Start

Run the full pipeline with:

```powershell
python "D:\condex 工作目录\douyin-video-pipeline\scripts\run_pipeline.py" "D:\path\to\long-video.mp4" --project-dir "D:\path\to\output-project"
```

If the user already has a curated clip JSON, render vertical outputs directly:

```powershell
python "D:\condex 工作目录\douyin-video-pipeline\scripts\render_optimized_shorts.py" "D:\path\to\long-video.mp4" "D:\path\to\transcript.json" "D:\path\to\curated_clips.json" --output-dir "D:\path\to\optimized_shorts"
```

## Expected Inputs

- A local source video path
- Optional curated clip JSON with fields such as `start`, `end`, `duration`, `label`, `headline`, and `subheadline`
- Optional subtitle burn-in via `--with-subtitles`

## Workflow

1. Default to `scripts\run_pipeline.py` when the user wants the whole process.
2. Use `scripts\transcribe_video.py` if only transcript generation is needed.
3. Use `scripts\suggest_clips.py` to create candidate ranges from transcript text.
4. Use `scripts\export_clips.py` to batch cut selected ranges.
5. Use `scripts\render_optimized_shorts.py` to produce clean vertical outputs for publishing.

## Notes

- The title block is positioned below the Douyin top UI safe area and above the main video, so it guides attention without covering the subject.
- The current clip ranking is heuristic. For high-volume first-pass production, that is intentional.
- Fonts default to Microsoft YaHei on Windows. If a machine lacks `msyh.ttc` or `msyhbd.ttc`, update the font paths in `scripts\render_optimized_shorts.py`.
- For GitHub use, start with the repo root files in this folder. For local Codex use, the same folder can be copied into `$CODEX_HOME/skills`.
