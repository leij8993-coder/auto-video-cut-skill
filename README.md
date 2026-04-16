# Douyin Video Pipeline

Turn one long interview, podcast, speech, or panel into a batch of clean Douyin-ready short videos.

This project packages a practical first-pass workflow for creators who want volume first, polish second:

- transcribe long-form video
- discover strong short-form moments
- batch export candidate clips
- package them into clean `1080x1920` vertical videos
- keep headline overlays out of Douyin's top UI and out of the main subject area

## Why This Exists

Most long-video-to-short-video tools overpromise and underdeliver. This repo takes a more useful approach:

- keep the pipeline simple
- make outputs easy to review in bulk
- optimize for repeatable production
- leave room for later refinement, captions, hooks, and cover design

It is especially useful when you want to quickly spread one long source video into many publishable short clips without building a full editing system from scratch.

## What You Get

- `faster-whisper` transcription into structured JSON
- heuristic clip ranking for information-dense moments
- batch cutting with `ffmpeg`
- clean vertical packaging for Douyin-style publishing
- Chinese title overlays with a safer screen position
- a Codex-compatible `SKILL.md` so the same workflow can be reused as a skill

## Output Style

The vertical renderer is tuned for a practical publishing baseline:

- `1080x1920` portrait output
- blurred full-screen background
- main video centered and preserved
- Chinese title block placed below the Douyin top UI
- title visually close to the video for guidance
- no subtitle burn-in by default

## Repo Structure

```text
douyin-video-pipeline/
|-- SKILL.md
|-- README.md
|-- LICENSE
|-- pyproject.toml
|-- requirements.txt
|-- .gitignore
|-- agents/
|   `-- openai.yaml
|-- examples/
|   `-- curated_clips.example.json
`-- scripts/
    |-- run_pipeline.py
    |-- transcribe_video.py
    |-- suggest_clips.py
    |-- export_clips.py
    `-- render_optimized_shorts.py
```

## Quick Start

### 1. Install dependencies

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 2. Run the first-pass pipeline

```powershell
python .\scripts\run_pipeline.py "D:\videos\long-video.mp4" --project-dir ".\demo-output"
```

This generates:

- `demo-output\transcript.json`
- `demo-output\clip_suggestions.json`
- `demo-output\clips\`

### 3. Curate the best segments

Take the suggestions and turn them into a `curated_clips.json` using the shape in [examples/curated_clips.example.json](./examples/curated_clips.example.json).

Each curated clip should contain:

- `label`
- `start`
- `end`
- `duration`
- `headline`
- `subheadline`

### 4. Render clean vertical outputs

```powershell
python .\scripts\render_optimized_shorts.py "D:\videos\long-video.mp4" ".\demo-output\transcript.json" ".\demo-output\curated_clips.json" --output-dir ".\demo-output\optimized_shorts"
```

If you want burned subtitles:

```powershell
python .\scripts\render_optimized_shorts.py "D:\videos\long-video.mp4" ".\demo-output\transcript.json" ".\demo-output\curated_clips.json" --output-dir ".\demo-output\optimized_shorts" --with-subtitles
```

## Script Overview

### `scripts/run_pipeline.py`

One command to run transcription, suggestion generation, and source clip export.

### `scripts/transcribe_video.py`

Uses `faster-whisper` to produce timestamped transcript JSON with segment and word timing data.

### `scripts/suggest_clips.py`

Scores transcript ranges with simple heuristics such as keyword density, pacing, and duration fit.

### `scripts/export_clips.py`

Cuts the top suggested ranges into standalone source clips.

### `scripts/render_optimized_shorts.py`

Renders portrait outputs with title overlays and optional burned subtitles.

## Example Use Cases

- turn a 90-minute interview into 10 to 20 short videos
- process founder podcasts into topic-based social clips
- turn recorded livestreams into first-pass publishable assets
- build a lightweight content factory around guest conversations

## Use As A Codex Skill

This repo also doubles as a Codex skill.

1. Copy the whole folder into your Codex skills directory.
2. Keep the folder name as `douyin-video-pipeline`.
3. Invoke it when you want to split a long local video into multiple short clips.

The skill entrypoint and guidance live in [SKILL.md](./SKILL.md).

## Limitations

- clip ranking is heuristic, not semantic understanding
- title copy still depends on manual judgment
- face tracking and smart reframing are not included
- the default fonts target Windows
- multilingual and Chinese ASR quality depends on model choice and source quality

## Roadmap Ideas

- better clip scoring with topic shifts and hook detection
- automatic Chinese title suggestions
- smart cover generation
- face-aware reframing
- publish-pack generation for titles, hashtags, and first comments

## License

MIT
