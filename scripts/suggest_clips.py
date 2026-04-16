#!/usr/bin/env python3
import argparse
import json
import re
from pathlib import Path


KEYWORDS = {
    "ai",
    "robot",
    "robotics",
    "future",
    "singularity",
    "mars",
    "tesla",
    "spacex",
    "china",
    "factory",
    "manufacturing",
    "jobs",
    "work",
    "civilization",
    "consciousness",
    "energy",
    "autonomy",
    "optimus",
    "intelligence",
    "economy",
    "government",
    "america",
    "star trek",
    "terminator",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Suggest short-form clip ranges from a transcript JSON file."
    )
    parser.add_argument("transcript", help="Transcript JSON path")
    parser.add_argument(
        "--output",
        default="clip_suggestions.json",
        help="Output JSON path for clip suggestions",
    )
    parser.add_argument(
        "--min-seconds",
        type=float,
        default=45.0,
        help="Minimum clip length",
    )
    parser.add_argument(
        "--max-seconds",
        type=float,
        default=175.0,
        help="Maximum clip length",
    )
    parser.add_argument(
        "--max-gap",
        type=float,
        default=2.5,
        help="Max silence gap allowed inside a candidate clip",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=12,
        help="How many top suggestions to keep",
    )
    return parser.parse_args()


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def score_clip(text: str, duration: float) -> tuple[float, dict]:
    text_norm = normalize_text(text)
    text_lower = text_norm.lower()
    word_count = len(re.findall(r"\b[\w'-]+\b", text_lower))
    keyword_hits = sum(1 for kw in KEYWORDS if kw in text_lower)
    question_hits = text_norm.count("?")
    sentence_hits = max(1, len(re.findall(r"[.!?]", text_norm)))
    density = word_count / max(duration, 1.0)
    length_bonus = max(0.0, 1.0 - abs(duration - 95.0) / 95.0)
    keyword_score = keyword_hits * 2.5
    question_score = question_hits * 1.2
    density_score = max(0.0, min(6.0, density - 1.0))
    punctuation_score = min(3.0, sentence_hits / 3.0)
    total = keyword_score + question_score + density_score + punctuation_score + length_bonus
    return total, {
        "word_count": word_count,
        "keyword_hits": keyword_hits,
        "question_hits": question_hits,
        "sentence_hits": sentence_hits,
        "density": round(density, 3),
        "length_bonus": round(length_bonus, 3),
    }


def main() -> int:
    args = parse_args()
    transcript = json.loads(Path(args.transcript).read_text(encoding="utf-8"))
    segments = transcript["segments"]
    candidates = []

    segment_count = len(segments)
    for start_index in range(segment_count):
        start = segments[start_index]["start"]
        texts = []
        last_end = start
        for end_index in range(start_index, segment_count):
            segment = segments[end_index]
            gap = segment["start"] - last_end
            duration = segment["end"] - start
            if end_index > start_index and gap > args.max_gap:
                break
            if duration > args.max_seconds:
                break
            texts.append(segment["text"])
            last_end = segment["end"]
            if duration < args.min_seconds:
                continue

            clip_text = normalize_text(" ".join(texts))
            score, details = score_clip(clip_text, duration)
            candidates.append(
                {
                    "start": round(start, 3),
                    "end": round(segment["end"], 3),
                    "duration": round(duration, 3),
                    "score": round(score, 3),
                    "score_details": details,
                    "text": clip_text,
                }
            )

    candidates.sort(key=lambda item: item["score"], reverse=True)

    deduped = []
    for candidate in candidates:
        overlap = False
        for existing in deduped:
            latest_start = max(candidate["start"], existing["start"])
            earliest_end = min(candidate["end"], existing["end"])
            overlap_seconds = max(0.0, earliest_end - latest_start)
            overlap_ratio = overlap_seconds / min(candidate["duration"], existing["duration"])
            if overlap_ratio >= 0.65:
                overlap = True
                break
        if not overlap:
            deduped.append(candidate)
        if len(deduped) >= args.top_k:
            break

    output = {
        "source_transcript": str(Path(args.transcript).resolve()),
        "constraints": {
            "min_seconds": args.min_seconds,
            "max_seconds": args.max_seconds,
            "max_gap": args.max_gap,
            "top_k": args.top_k,
        },
        "clips": deduped,
    }
    output_path = Path(args.output).resolve()
    output_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(deduped)} clip suggestions to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
