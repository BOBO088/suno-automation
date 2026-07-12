---
name: chord-bpm-key-analyzer
description: Analyze a song's musical structure (BPM, key, chord progression, energy curve) from an audio file using ffmpeg + numpy + scipy. No librosa/essentia required. Use when the user wants to know a song's tempo/musical key/chords, prepare metadata for distribution, or build a style prompt from a reference track.
---

# Chord / BPM / Key Analyzer

## What it does
- Detects **BPM** (tempo) via onset autocorrelation
- Detects **musical key** (24 keys: 12 major + 12 minor) via chroma Krumhansl-Schmuckler correlation
- Estimates **chord progression** at 2-bar resolution
- Plots **energy curve** (RMS over time, 1s windows)
- Reports **LUFS / dBTP / LRA** via ffmpeg loudnorm (Spotify standard)

## When to use
- User says "分析这首歌的 BPM / 调式 / 和弦"
- Building metadata for distribution
- Verifying AI-generated song matches a style prompt (e.g. "is it really 76 BPM mid-tempo?")
- Reverse-engineering a reference track's style prompt

## Input
- Audio file: WAV / MP3 / FLAC / M4A (any ffmpeg-supported format)
- Optional: `--section {chorus,intro,full}` to limit analysis to a section

## Output
- JSON to stdout
- ASCII energy curve + key/BPM summary to stderr

## Usage
```bash
python3 scripts/analyze.py <audio_file> [--section {intro|chorus|full}] [--json-out path]
```

## Dependencies
- `ffmpeg` + `ffprobe` (in PATH)
- `numpy`, `scipy` (both pre-installed on this machine)
- No internet / no PyPI required

## Algorithm details
- **BPM**: load mono 22050 Hz → STFT onset envelope → autocorrelation → peak in 60-180 BPM range
- **Key**: 12-bin chroma (FFT magnitude folded into pitch classes) → correlate with 24 Krumhansl-Schmuckler templates → argmax
- **Chord**: windowed chroma (4s) → correlate with 24 major/minor triad templates → smooth → dedupe consecutive duplicates
- **Energy**: RMS in 1s windows from ffmpeg `astats` output

## Caveats
- Single-mic AI vocals can confuse the chord detector (vocal harmonics leak into chroma) — for AI songs expect ~60% chord accuracy, but key/BPM are reliable
- Output is best-effort, not a substitute for a human musician
