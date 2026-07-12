---
name: lyric-video-generator
description: Generate a static-cover + scrolling-lyrics music video (9:16 抖音 / 16:9 B站) from an audio file + lyrics.txt + cover image. Uses PIL for frame rendering and ffmpeg for video muxing. No moviepy, no internet. Use when the user says "做歌词视频 / 字幕 MV / 抖音视频 / B站视频" from a finished song.
---

# Lyric Video Generator

## What it does
- Render scrolling lyric video synced to audio duration
- Two aspect ratios:
  - **9:16 vertical (1080×1920)** — 抖音 / TikTok
  - **16:9 horizontal (1920×1080)** — B站 / YouTube
- Visual style: cover as background, current line highlighted, previous/next lines as context
- Optional Chinese font (PingFang/Hiragino/Songti)

## When to use
- User says "做歌词视频" / "字幕 MV" / "抖音视频" / "B站视频"
- User has finished `output/<song>/upload/audio.wav` + `lyrics.txt` + `cover_1440.png`

## Input
- `--audio <wav|mp3>` (required)
- `--lyrics <txt>` (required, one line per lyric, plain text, no timestamps)
- `--cover <png|jpg>` (required, will be darkened + blurred as background)
- `--title <song name>` (optional, displayed at top)
- `--out <mp4>` (required)
- `--aspect {9:16|16:9}` (default 9:16)
- `--font <path>` (optional, default uses system PingFang/Hiragino)

## Output
- Single MP4 file (H.264 + AAC, yuv420p, faststart for streaming)
- Target bitrate 8 Mbps video + 192 kbps audio
- File size: ~10 MB per minute of audio

## Algorithm
- Load audio duration via ffprobe
- Split lyrics lines evenly across duration (`N lines / duration = per_line_time`)
- Render N+2 frames at 2 fps (cheap), interpolate via ffmpeg `-r 30`
- For each frame: PIL draws background (cover blurred + darkened) + 3 lines of lyrics (current highlighted, above + below as context)
- ffmpeg combines frames + audio into final MP4

## Caveats
- No per-line timing sync (LRC not required) — assumes uniform line timing
- If lyrics file has [Verse][Chorus] tags, they are stripped automatically
- Total lyric video length is clamped to audio duration (no fade-out added)

## Dependencies
- ffmpeg + ffprobe (in PATH)
- PIL (pre-installed)
- numpy (pre-installed)
- Optional: Chinese font file path (otherwise uses system default)
