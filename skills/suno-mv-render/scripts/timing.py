"""Shared timing and audio helpers for suno-mv-render.

Used by align_lyrics.py and render_mv.py. Kept dependency-light
(only ffmpeg/ffprobe + stdlib + json) so this module always imports.
"""
from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional


STRUCTURE_TAG_RE = re.compile(r"\[([^\]]+)\]")
DELIVERY_NOTE_RE = re.compile(r"\([^)]*\)")
# Lines with only whitespace / punctuation / tildes count as "non-lyric"
NON_LYRIC_RE = re.compile(r"^[\s\~\u2026\u3002\uff0c\u3001\uff01\uff1f\.\,\!\?]*$")


@dataclass
class TimedLine:
    text: str
    start: float
    end: float


def get_audio_duration_sec(audio_path: Path) -> float:
    """Read audio duration via ffprobe. Returns seconds, 3 decimals."""
    out = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(audio_path),
    ], text=True).strip()
    return float(out)


def parse_lyrics(lyrics_path: Path) -> list[dict]:
    """Parse a Suno-style lyrics file into ordered segments.

    Returns a flat list of segments, each:
        {"section": str, "text": str, "is_ambient": bool, "line_no": int}

    Sections are tagged with [Verse 1] / [Chorus] / etc. Lines containing
    only delivery notes (parenthesized) are preserved as ambient.
    Lines with only tildes / punctuation are treated as ambient.
    """
    segments: list[dict] = []
    current_section = "intro"
    line_no = 0
    for raw in lyrics_path.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        # Skip parenthesized delivery notes entirely - they are not
        # timed audio content, just in-line performance directions.
        stripped = line.strip()
        if stripped.startswith("(") and stripped.endswith(")"):
            continue
        m = STRUCTURE_TAG_RE.match(line)
        if m and len(m.group(1)) < 40 and ("(" not in m.group(1)):
            # Heuristic: [verse 1], [chorus], [bridge] are tags; long
            # bracketed text (e.g. delivery notes) is content.
            current_section = m.group(1).strip().lower()
            continue
        # Mark as ambient if line is pure punctuation / tildes (held notes)
        is_ambient = bool(NON_LYRIC_RE.match(line.strip()))
        segments.append({
            "section": current_section,
            "text": line.strip(),
            "is_ambient": is_ambient,
            "line_no": line_no,
        })
        line_no += 1
    return segments


def load_timing(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save_timing(timing: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(timing, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def lines_from_timing(timing: dict) -> list[TimedLine]:
    return [TimedLine(**ln) for ln in timing["lines"]]


def assign_ambient_segments(
    segments: list[dict],
    timed_lines: list[TimedLine],
    duration: float,
) -> list[TimedLine]:
    """Fill in start/end for ambient segments by using gaps.

    Walks segments in order. Lyric segments pull start/end from timed_lines
    (matched by text). Ambient segments get the time gap between the
    previous lyric end and the next lyric start. Falls back to 4s each
    for intro (first ambient) and outro (last ambient).
    """
    out: list[TimedLine] = []
    timed_idx = 0
    prev_end = 0.0

    # Identify ambient clusters at start (intro) and end (outro)
    first_lyric_idx = next(
        (i for i, s in enumerate(segments) if not s["is_ambient"]),
        len(segments),
    )
    last_lyric_idx = next(
        (i for i, s in reversed(list(enumerate(segments))) if not s["is_ambient"]),
        -1,
    )

    for i, seg in enumerate(segments):
        if not seg["is_ambient"]:
            # Should match a timed_line
            if timed_idx < len(timed_lines):
                tl = timed_lines[timed_idx]
                out.append(tl)
                prev_end = tl.end
                timed_idx += 1
            else:
                # Out of timed lines - put at prev_end
                out.append(TimedLine(text=seg["text"], start=prev_end, end=prev_end + 2.0))
                prev_end += 2.0
        else:
            # Ambient - find gap
            if i < first_lyric_idx:
                # Intro cluster - distribute equally until first lyric
                intro_count = first_lyric_idx
                per = (timed_lines[0].start if timed_lines else duration) / max(intro_count, 1)
                start = i * per
                end = start + per
            elif i > last_lyric_idx:
                # Outro cluster
                outro_count = len(segments) - last_lyric_idx - 1
                per = (duration - prev_end) / max(outro_count, 1)
                start = prev_end + (i - last_lyric_idx - 1) * per
                end = start + per
            else:
                # Mid-song interlude - use gap between prev lyric end and next lyric start
                next_seg = segments[i + 1] if i + 1 < len(segments) else None
                next_start = timed_lines[timed_idx].start if timed_idx < len(timed_lines) else duration
                gap = max(next_start - prev_end, 0.5)
                start = prev_end
                end = next_start
            out.append(TimedLine(text=seg["text"], start=start, end=end))
            prev_end = end
    return out
