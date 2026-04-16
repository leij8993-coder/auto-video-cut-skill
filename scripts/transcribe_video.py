#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from faster_whisper import WhisperModel


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Transcribe a video into timestamped JSON using faster-whisper."
    )
    parser.add_argument("input", help="Input video or audio path")
    parser.add_argument(
        "--output",
        default="transcript.json",
        help="Path for the transcript JSON output",
    )
    parser.add_argument(
        "--model",
        default="tiny.en",
        help="Whisper model name, for example tiny.en, base.en, or small.en",
    )
    parser.add_argument("--device", default="cpu", help="Inference device")
    parser.add_argument(
        "--compute-type",
        default="int8",
        help="CTranslate2 compute type, for example int8 or float16",
    )
    parser.add_argument(
        "--beam-size",
        type=int,
        default=1,
        help="Beam size for decoding",
    )
    parser.add_argument(
        "--language",
        default=None,
        help="Force a language code if known, for example en or zh",
    )
    parser.add_argument(
        "--initial-prompt",
        default="This is a technology interview about Elon Musk, AI, robotics, singularity, work, China, manufacturing, Mars, energy, and the future.",
        help="Optional prompt to stabilize named entities and topic vocabulary",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    model = WhisperModel(args.model, device=args.device, compute_type=args.compute_type)
    segments, info = model.transcribe(
        args.input,
        vad_filter=True,
        beam_size=args.beam_size,
        language=args.language,
        condition_on_previous_text=False,
        word_timestamps=True,
        initial_prompt=args.initial_prompt,
    )

    output = {
        "source": str(Path(args.input).resolve()),
        "model": args.model,
        "language": info.language,
        "language_probability": info.language_probability,
        "duration_seconds": info.duration,
        "segments": [],
    }

    for segment in segments:
        words = []
        if segment.words:
            for word in segment.words:
                words.append(
                    {
                        "start": round(word.start, 3),
                        "end": round(word.end, 3),
                        "word": word.word,
                        "probability": round(word.probability, 4),
                    }
                )

        output["segments"].append(
            {
                "id": segment.id,
                "start": round(segment.start, 3),
                "end": round(segment.end, 3),
                "text": segment.text.strip(),
                "avg_logprob": round(segment.avg_logprob, 4),
                "no_speech_prob": round(segment.no_speech_prob, 4),
                "words": words,
            }
        )

    output_path = Path(args.output).resolve()
    output_path.write_text(
        json.dumps(output, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Wrote transcript to {output_path}")
    print(
        json.dumps(
            {
                "language": output["language"],
                "language_probability": output["language_probability"],
                "segments": len(output["segments"]),
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
