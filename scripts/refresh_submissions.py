#!/usr/bin/env python3
"""批量刷新 30 首歌的 upload/submission.md。

调用 generate_song.build_submission() 重新生成符合 5 文件铁律 v2 的模板内容，
直接覆盖每首 upload/submission.md（不依赖 --upload-only 的存在性跳过逻辑）。

不动 wav / lyrics / 封面。

用法：
  python3 scripts/refresh_submissions.py           # 全部 30 首
  python3 scripts/refresh_submissions.py 破阵印 不屈   # 子集

异常：
  - 缺失 source/brief.txt 或 source/lyrics.txt 的歌会被跳过
  - 缺 v1.wav 时 duration = 0
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT_SCRIPT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_SCRIPT))
from scripts.generate_song import build_submission

ROOT = Path(__file__).resolve().parent.parent


def ffprobe_duration(p: Path) -> float:
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
            capture_output=True, text=True, check=True,
        )
        return float((out.stdout or "0").strip() or 0)
    except Exception:
        return 0.0


def read_title(song_dir: Path) -> str:
    brief = song_dir / "source" / "brief.txt"
    if not brief.exists():
        return song_dir.name
    for line in brief.read_text(encoding="utf-8").splitlines():
        if "歌曲名称" in line and "】" in line:
            return line.split("】", 1)[1].strip()
    return song_dir.name


def find_v1_wav(song_dir: Path) -> Path | None:
    candidates = [
        song_dir / f"{song_dir.name}_v1.wav",
        song_dir / "upload" / f"{song_dir.name}_v1.wav",
        song_dir / "upload" / "audio.wav",
    ]
    for p in candidates:
        if p.exists():
            return p
    globs = list(song_dir.glob("*_v1.wav")) + list((song_dir / "upload").glob("*_v1.wav")) if (song_dir / "upload").exists() else []
    return globs[0] if globs else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("songs", nargs="*", help="指定歌名；空 = 全部 output/*/")
    args = ap.parse_args()

    if args.songs:
        song_dirs = [ROOT / "output" / name for name in args.songs]
    else:
        song_dirs = sorted(d for d in (ROOT / "output").iterdir() if d.is_dir())

    ok = skip = fail = 0
    for song_dir in song_dirs:
        if not (song_dir / "source" / "brief.txt").exists() or not (song_dir / "source" / "lyrics.txt").exists():
            print(f"SKIP {song_dir.name} (缺 source/brief.txt 或 source/lyrics.txt)")
            skip += 1
            continue

        title = read_title(song_dir)
        v1 = find_v1_wav(song_dir)
        duration = ffprobe_duration(v1) if v1 else 0.0
        upload_audio_name = v1.name if v1 else f"{song_dir.name}_v1.wav"

        body = build_submission(song_dir, title, duration, upload_audio_name)
        sub_path = song_dir / "upload" / "submission.md"
        try:
            sub_path.write_text(body, encoding="utf-8")
            print(f"  ✓ {song_dir.name} → {sub_path.name} ({len(body)} chars, dur={duration:.1f}s)")
            ok += 1
        except Exception as e:
            print(f"  ✗ {song_dir.name} 失败: {e}")
            fail += 1

    print(f"\n=== summary: OK={ok}  SKIP={skip}  FAIL={fail} ===")
    sys.exit(0 if fail == 0 else 1)


if __name__ == "__main__":
    main()
