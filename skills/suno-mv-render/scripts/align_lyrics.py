#!/usr/bin/env python3
"""Align lyrics to audio using stable_whisper, with structure-based fallback.

Usage:
    python align_lyrics.py --audio song.wav --lyrics lyrics.txt --out timing.json [--model small] [--language zh]

Produces timing.json:
{
  "audio_duration_sec": 215.4,
  "language": "zh",
  "model": "small",
  "method": "whisper" | "structure",
  "lines": [
    {"text": "凌晨三点的街头 只有路灯 还在亮着", "start": 18.2, "end": 23.7},
    ...
  ]
}

If stable_whisper is unavailable or fails, falls back to structure-based
timing (proportional to line count per [Section]).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Make sibling import work
sys.path.insert(0, str(Path(__file__).parent))
from timing import (  # noqa: E402
    get_audio_duration_sec,
    parse_lyrics,
    save_timing,
    TimedLine,
)


# ---------------------------------------------------------------- Whisper path

def align_with_whisper(
    audio: Path,
    lyrics_lines: list[str],
    duration: float,
    model_name: str,
    language: str,
) -> list[TimedLine]:
    """Run stable_whisper with initial_prompt = lyrics for force-alignment."""
    import stable_whisper

    # Initial prompt is critical for Chinese - gives Whisper the exact
    # lyrics to align against (instead of free transcribing).
    prompt_text = "\n".join(lyrics_lines[:20])  # first 20 lines is plenty
    print(f"[whisper] loading model={model_name} language={language}", file=sys.stderr)
    model = stable_whisper.load_model(model_name)

    print(f"[whisper] transcribing {audio.name}...", file=sys.stderr)
    result = model.transcribe(
        str(audio),
        language=language,
        initial_prompt=prompt_text,
        word_timestamps=True,
    )

    # stable_whisper exposes per-word timings via result.segments
    # Each segment.words has: word, start, end, probability
    word_level: list[tuple[str, float, float]] = []
    for seg in result.segments:
        for w in (seg.words or []):
            word_level.append((w.word.strip(), float(w.start or 0.0), float(w.end or 0.0)))

    # Force-align lyric lines to word stream. For each lyric line, find the
    # smallest contiguous span of words whose concatenation roughly equals
    # the line text.
    timed: list[TimedLine] = []
    cursor = 0
    for line in lyrics_lines:
        line_clean = line.replace(" ", "").replace("\u3000", "")
        if not line_clean:
            timed.append(TimedLine(text=line, start=0.0, end=0.0))
            continue
        # Greedy match: find a window in word_level[cursor:] whose chars
        # concatenated (stripped of spaces) equals line_clean.
        matched = False
        for window_end in range(cursor + 1, min(cursor + 60, len(word_level) + 1)):
            joined = "".join(w[0] for w in word_level[cursor:window_end]).replace(" ", "").replace("\u3000", "")
            # Lenient match - lyrics often have punctuation/whitespace we strip
            if joined == line_clean or joined.startswith(line_clean) or line_clean.startswith(joined[:max(1, len(joined) - 3)]):
                start = word_level[cursor][1]
                end = word_level[window_end - 1][2]
                timed.append(TimedLine(text=line, start=start, end=end))
                cursor = window_end
                matched = True
                break
        if not matched:
            # Fallback: estimate from previous line + average line length
            prev_end = timed[-1].end if timed else 0.0
            avg = max(duration / max(len(lyrics_lines), 1), 2.0)
            timed.append(TimedLine(text=line, start=prev_end, end=prev_end + avg))

    # Clamp to audio duration
    for tl in timed:
        tl.start = max(0.0, min(tl.start, duration))
        tl.end = max(tl.start + 0.3, min(tl.end, duration))

    return timed


# -------------------------------------------------------------- Fallback path

def align_with_structure(
    segments: list[dict],
    duration: float,
) -> list[TimedLine]:
    """Distribute audio time across segments proportional to line count.

    Lyric segments and ambient segments in the same section share time
    equally. Sections themselves are weighted by their line counts.
    """
    # Group segments by section, count lyric lines per section
    sections: dict[str, list[int]] = {}
    for i, seg in enumerate(segments):
        sections.setdefault(seg["section"], []).append(i)

    # Reserve intro (first 8% of duration or 6s, whichever smaller) and
    # outro (last 8% or 6s).
    intro_reserve = min(duration * 0.08, 6.0)
    outro_reserve = min(duration * 0.08, 6.0)
    middle_duration = duration - intro_reserve - outro_reserve

    # Total lyric weight = count of non-ambient segments
    lyric_count = sum(1 for s in segments if not s["is_ambient"])
    # Each segment gets middle_duration / max(lyric_count, 1) as base
    per_segment = middle_duration / max(lyric_count, 1)

    timed: list[TimedLine] = []
    t = intro_reserve
    for seg in segments:
        if seg["is_ambient"]:
            # Ambient: split ambient time within section evenly
            section_ambient = sum(1 for s in segments if s["section"] == seg["section"] and s["is_ambient"])
            ambient_dur = min(per_segment * 0.6, 4.0)
            timed.append(TimedLine(text=seg["text"], start=t, end=t + ambient_dur))
            t += ambient_dur
        else:
            timed.append(TimedLine(text=seg["text"], start=t, end=t + per_segment))
            t += per_segment
    # Ensure final line ends at duration - outro_reserve (leave outro for ambient)
    if timed:
        timed[-1].end = min(duration - outro_reserve, timed[-1].end)
    return timed


# ---------------------------------------------------------------------- CLI

def main() -> int:
    p = argparse.ArgumentParser(description="Align lyrics to audio for MV rendering")
    p.add_argument("--audio", required=True, type=Path)
    p.add_argument("--lyrics", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--model", default="small", help="Whisper model: tiny|base|small|medium|large-v3")
    p.add_argument("--language", default="zh", help="Language hint: zh|en|ja|...")
    p.add_argument("--force-fallback", action="store_true", help="Skip Whisper, use structure timing")
    args = p.parse_args()

    duration = get_audio_duration_sec(args.audio)
    print(f"[info] audio duration: {duration:.2f}s", file=sys.stderr)

    segments = parse_lyrics(args.lyrics)
    lyric_lines = [s["text"] for s in segments if not s["is_ambient"]]
    print(f"[info] parsed {len(segments)} segments ({len(lyric_lines)} lyric, "
          f"{len(segments) - len(lyric_lines)} ambient)", file=sys.stderr)

    method = "structure"
    timed_lines: list[TimedLine] = []
    model_used = None

    if not args.force_fallback:
        try:
            timed_lines = align_with_whisper(
                audio=args.audio,
                lyrics_lines=lyric_lines,
                duration=duration,
                model_name=args.model,
                language=args.language,
            )
            method = "whisper"
            model_used = args.model
        except Exception as e:
            print(f"[warn] whisper failed: {e}. Falling back to structure timing.",
                  file=sys.stderr)
            timed_lines = []

    if method == "structure":
        timed_lines = align_with_structure(segments, duration)

    # Now expand timed_lines back to cover all segments (including ambient)
    # so render_mv.py can use one consistent list.
    # Re-derive using assign_ambient_segments from timing.py.
    from timing import assign_ambient_segments
    full_timed = assign_ambient_segments(segments, timed_lines, duration)

    timing_doc = {
        "audio_duration_sec": round(duration, 3),
        "language": args.language,
        "model": model_used or "structure",
        "method": method,
        "lines": [
            {"text": tl.text, "start": round(tl.start, 3), "end": round(tl.end, 3)}
            for tl in full_timed
        ],
    }
    save_timing(timing_doc, args.out)
    print(f"[ok] wrote {args.out} ({len(full_timed)} timed entries, method={method})",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
