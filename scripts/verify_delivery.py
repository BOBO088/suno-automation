#!/usr/bin/env python3
"""
番茄平台交付物自动验收脚本

用法：
  python3 scripts/verify_delivery.py output/夏夜
  python3 scripts/verify_delivery.py output/夏夜 --strict   # 任何警告也视为失败

验收项依据：AGENTS.md 「第六步 a：交付标准（番茄音乐创作中心 — 权威）」
母带级检测依据：扶摇 SUNO 教程 V2 §4.1 10 项检测（已自动 6 项：响度/峰值/动态/位深度/立体声/底噪；
            需人工/工具 4 项：低频/高频/中频/单声道/齿音 → Landr/Ozone/iZotope）
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

# 番茄平台硬要求（来自 AGENTS.md 权威章节）
REQ = {
    "audio": {
        "formats": {"wav", "mp3"},
        "min_hz": 44100,
        "min_bit": 16,
        "channels_required": 2,
        "max_bytes": 50 * 1024 * 1024,
    },
    "lyrics": {
        "format": "txt",
        "max_bytes": 1 * 1024 * 1024,
        "forbidden_tokens": [r"\[\d{2}:\d{2}", r"\[Verse\]", r"\[Chorus\]",
                             r"\[Pre-Chorus\]", r"\[Bridge\]", r"\[Outro\]", r"\[End\]"],
    },
    "cover": {
        "formats": {"jpg", "jpeg", "png"},
        "min_dim": 1550,
        "max_bytes": 10 * 1024 * 1024,
    },
}


def get_audio_meta(path: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a:0",
         "-show_entries", "stream=sample_rate,bits_per_raw_sample,channels,codec_name:format=duration,bit_rate",
         "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    )
    meta = json.loads(out.stdout)
    s = meta.get("streams", [{}])[0]
    f = meta.get("format", {})
    return {
        "codec": s.get("codec_name", ""),
        "hz": int(s.get("sample_rate", 0) or 0),
        "bits": int(s.get("bits_per_raw_sample", 0) or 0),
        "channels": int(s.get("channels", 0) or 0),
        "duration": float(f.get("duration", 0) or 0),
        "bit_rate": int(f.get("bit_rate", 0) or 0),
    }


def get_audio_mastering(path: Path) -> dict:
    """ffmpeg loudnorm 二次扫描获取 LUFS / True Peak / LRA。

    教程 4.1 标准（Spotify）：
      - LUFS: -14 ± 2
      - True Peak: < -0.5 dBTP
      - LRA (动态范围): 5-15
    WARN 级（不阻断）：番茄页面只要求 16bit/44100Hz/双声道，没明确要求 LUFS。
    """
    try:
        out = subprocess.run(
            [
                "ffmpeg", "-i", str(path),
                "-af", "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json",
                "-f", "null", "-",
            ],
            capture_output=True, text=True, timeout=60,
        )
        text = out.stderr
        start = text.rfind('{')
        end = text.rfind('}') + 1
        if start < 0 or end <= start:
            return {"lufs": None, "true_peak": None, "lra": None}
        data = json.loads(text[start:end])
        return {
            "lufs": float(data.get("input_i", 0)),
            "true_peak": float(data.get("input_tp", 0)),
            "lra": float(data.get("input_lra", 0)),
        }
    except Exception as e:
        return {"lufs": None, "true_peak": None, "lra": None, "error": str(e)[:80]}


def get_image_meta(path: Path) -> dict:
    out = subprocess.run(
        ["sips", "-g", "pixelWidth", "-g", "pixelHeight", "-g", "format", str(path)],
        capture_output=True, text=True, check=True,
    )
    meta = {"format": "", "w": 0, "h": 0}
    for line in out.stdout.splitlines():
        if "pixelWidth:" in line:
            meta["w"] = int(line.split(":")[1].strip())
        elif "pixelHeight:" in line:
            meta["h"] = int(line.split(":")[1].strip())
        elif "format:" in line:
            meta["format"] = line.split(":")[1].strip().lower()
    return meta


def get_stereo_correlation(p: Path) -> float | None:
    """用 ffmpeg aphasemeter 计算整体立体声相关度（-1 到 1，1=完全同相，0=独立，-1=反相）。"""
    try:
        out = subprocess.run(
            ["ffmpeg", "-i", str(p), "-af", "aphasemeter=video=0:phasing=0.01",
             "-f", "null", "-"],
            capture_output=True, text=True, timeout=60,
        )
        # aphasemeter 每帧输出 correlation 字段，取最后 10 帧平均
        vals = []
        for line in out.stderr.splitlines():
            m = re.search(r"correlation[:=]\s*(-?\d+\.\d+)", line, re.IGNORECASE)
            if m:
                vals.append(float(m.group(1)))
        if not vals:
            return None
        return sum(vals[-10:]) / min(10, len(vals))
    except Exception:
        return None


def get_noise_floor(p: Path) -> dict:
    """用 ffmpeg silencedetect 估算底噪：返回首尾静音段的噪声分贝。"""
    try:
        out = subprocess.run(
            ["ffmpeg", "-i", str(p), "-af", "silencedetect=noise=-50dB:d=0.5",
             "-f", "null", "-"],
            capture_output=True, text=True, timeout=60,
        )
        # 解析 silence_end / silence_start；末尾无静音意味着底噪 > -50dBFS
        has_trailing_silence = False
        leading_silence = None
        for line in out.stderr.splitlines():
            m_end = re.search(r"silence_end:\s*([\d.]+)", line)
            m_start = re.search(r"silence_start:\s*([\d.]+)", line)
            if m_end:
                leading_silence = float(m_end.group(1))
            if m_start:
                has_trailing_silence = False  # 出现新 silence_start 说明后面有声音
        # 简单判定：如果有 silence_end > 0 说明有静音段
        return {
            "leading_silence": leading_silence,
            "has_silence": leading_silence is not None,
        }
    except Exception:
        return {"leading_silence": None, "has_silence": False}


def check_audio_quality(p: Path, results: list, strict: bool):
    """扶摇教程 4.1 母带 10 项检测扩展（自动 6 项 / 需人工 4 项）。

    自动 6 项：
      - 响度 (LUFS)   ← check_audio 已做
      - 峰值 (TP)     ← check_audio 已做
      - 动态 (LRA)    ← check_audio 已做
      - 位深度 (≥16)  ← 本函数新增
      - 立体声相关度  ← 本函数新增
      - 底噪 (末尾静音) ← 本函数新增

    需人工/工具 4 项（仅提示，不阻断）：
      - 低频 (80Hz 以下干净) → Ozone EQ
      - 高频 (8kHz 以上不刺耳) → Ozone EQ
      - 中频 (250Hz-4kHz 平衡) → Ozone EQ
      - 齿音 (无刺耳 s) → iZotope de-esser
    """
    if not p.exists():
        return

    # 4. 位深度（ffprobe 已有数据，但 check_audio 未检查）
    try:
        m = get_audio_meta(p)
        bits = m.get("bits", 0)
        codec = m.get("codec", "?")
        if bits == 0:
            # mp3 / opus 等有损格式不报告位深度，宽松通过
            results.append(("音频", "位深度", f"⚠ 未知（{codec} 有损格式不报告）", strict))
        elif bits < REQ["audio"]["min_bit"]:
            results.append(("音频", "位深度", f"✗ {bits} bit < 16（不达标）", True))
        else:
            results.append(("音频", "位深度", f"✓ {bits} bit", False))
    except Exception as e:
        results.append(("音频", "位深度", f"⚠ 检测失败：{str(e)[:50]}", strict))

    # 5. 立体声相关度
    corr = get_stereo_correlation(p)
    if corr is None:
        results.append(("音频", "立体声", "⚠ aphasemeter 未输出（需 Ozone Imager）", strict))
    elif corr < 0.2:
        results.append(("音频", "立体声", f"⚠ 相关度 {corr:.2f}（< 0.2 偏相位问题）", strict))
    else:
        results.append(("音频", "立体声", f"✓ 相关度 {corr:.2f}", False))

    # 6. 底噪
    nf = get_noise_floor(p)
    if nf.get("has_silence"):
        results.append(("音频", "底噪", "✓ 检测到静音段（无连续底噪）", False))
    else:
        results.append(("音频", "底噪", "⚠ 无明显静音段（疑似底噪 > -50dBFS）", strict))

    # 7-10. 需人工/工具（仅提示）
    results.append(("音频", "频段", "⚠ 低/中/高频 需 Ozone EQ 人工核查", strict))
    results.append(("音频", "齿音", "⚠ 需 iZotope de-esser 人工核查", strict))


def check_audio(p: Path, results: list, strict: bool):
    if not p.exists():
        results.append(("音频", "存在性", "✗ 缺失 upload/audio.wav/audio.mp3 或 <歌名>_v1.wav/mp3", True))
        return
    ext = p.suffix.lstrip(".").lower()
    size = p.stat().st_size
    if ext not in REQ["audio"]["formats"]:
        results.append(("音频", "格式", f"✗ {ext}（需 WAV/MP3）", True))
    else:
        results.append(("音频", "格式", f"✓ {ext}", False))
    if size > REQ["audio"]["max_bytes"]:
        # 番茄页面未规定音频文件大小上限;50MB 是脚本软建议(约 5 分钟 16bit/44.1kHz/立体声 wav 物理大小)
        # 母带 wav 体积偏大可接受,只提示不阻断
        results.append(("音​频​", "大​小​", f"⚠ {size // 1024 // 1024}MB > 50MB（页面无硬限制,母带 wav 偏大可接受）", False))
    else:
        results.append(("音​频​", "大​小​", f"✓ {size // 1024} KB", False))
    try:
        m = get_audio_meta(p)
    except Exception as e:
        results.append(("音频", "元数据", f"✗ ffprobe 失败：{e}", True))
        return
    if m["hz"] < REQ["audio"]["min_hz"]:
        results.append(("音频", "采样率", f"✗ {m['hz']} Hz < 44100", True))
    else:
        results.append(("音频", "采样率", f"✓ {m['hz']} Hz", False))
    sev = m["channels"] != REQ["audio"]["channels_required"]
    results.append(("音频", "声道", f"{'✗' if sev else '✓'} {m['channels']}ch（需双声道）", sev))
    if m["duration"] < 30:
        results.append(("音频", "时长", f"⚠ {m['duration']:.1f}s 过短", strict))

    # 母带级检测（教程 4.1 标准，WARN 级）
    mm = get_audio_mastering(p)
    if mm.get("lufs") is not None:
        lufs = mm["lufs"]
        if -16 <= lufs <= -12:
            results.append(("音频", "响度", f"✓ {lufs:.1f} LUFS", False))
        else:
            results.append(("音频", "响度", f"⚠ {lufs:.1f} LUFS（建议 -14±2，未达 Spotify 标准）", strict))
    if mm.get("true_peak") is not None:
        tp = mm["true_peak"]
        if tp <= -0.5:
            results.append(("音频", "峰值", f"✓ {tp:.2f} dBTP", False))
        else:
            results.append(("音频", "峰值", f"⚠ {tp:.2f} dBTP（建议 < -0.5）", strict))
    if mm.get("lra") is not None:
        lra = mm["lra"]
        if 5 <= lra <= 15:
            results.append(("音频", "动态", f"✓ LRA {lra:.1f}", False))
        else:
            results.append(("音频", "动态", f"⚠ LRA {lra:.1f}（建议 5-15）", strict))


def find_upload_audio(song_dir: Path) -> Path:
    """5 文件交付铁律 v2 布局：v1.wav 在歌曲根目录，upload/ 里只有歌词+封面+submission。
    优先根目录 <歌名>_v1.wav，回退到 upload/，最后回退到 root _v1.mp3。"""
    candidates = [
        song_dir / f"{song_dir.name}_v1.wav",
        song_dir / f"{song_dir.name}_v1.mp3",
        song_dir / "upload" / "audio.wav",
        song_dir / "upload" / "audio.mp3",
        song_dir / "upload" / f"{song_dir.name}_v1.wav",
        song_dir / "upload" / f"{song_dir.name}_v1.mp3",
    ]
    found = next((p for p in candidates if p.exists()), None)
    if found:
        return found
    root_globs = sorted(song_dir.glob("*_v1.wav")) + sorted(song_dir.glob("*_v1.mp3"))
    upload_globs = sorted((song_dir / "upload").glob("*_v1.wav")) + sorted((song_dir / "upload").glob("*_v1.mp3"))
    fallback = root_globs + upload_globs
    return fallback[0] if fallback else song_dir / "upload" / "audio.mp3"


def check_musical(audio: Path, style_prompt: Path, results: list, strict: bool):
    """通过 chord-bpm-key-analyzer skill 检测 BPM/调式，与 style_prompt 声明对比。
    复用本地 skill：skills/chord-bpm-key-analyzer/scripts/analyze.py。
    仅 WARN，不阻断（AI 生成有随机性，style_prompt 写法也多样）。
    """
    skill_root = Path(__file__).parent.parent / "skills" / "chord-bpm-key-analyzer" / "scripts" / "analyze.py"
    if not skill_root.exists():
        results.append(("音乐", "分析器", "⚠ chord-bpm-key-analyzer skill 不存在", strict))
        return
    try:
        proc = subprocess.run(
            ["python3", str(skill_root), str(audio), "--section", "full"],
            capture_output=True, text=True, timeout=180,
        )
        if proc.returncode != 0:
            tail = (proc.stderr or "").strip().splitlines()[-1] if proc.stderr else ""
            results.append(("音乐", "分析器", f"⚠ analyze.py 失败 (rc={proc.returncode}) {tail[:40]}", strict))
            return
        # analyze.py 同时输出文本头和 JSON；只取 JSON 部分
        raw = proc.stdout
        start = raw.find("{")
        end = raw.rfind("}")
        if start < 0 or end <= start:
            raise ValueError("analyze.py 未输出 JSON")
        data = json.loads(raw[start:end + 1])
    except subprocess.TimeoutExpired:
        results.append(("音乐", "分析器", "⚠ 分析超时 (180s)", strict))
        return
    except Exception as e:
        results.append(("音乐", "分析器", f"⚠ {e}", strict))
        return

    bpm = data.get("bpm")
    key = data.get("key")
    bpm_conf = data.get("bpm_confidence", 0)
    key_conf = data.get("key_confidence", 0)
    if bpm:
        results.append(("音乐", "BPM", f"✓ {bpm} (conf={bpm_conf:.2f})", False))
    else:
        results.append(("音乐", "BPM", "⚠ 未检测到", strict))
    if key:
        results.append(("音乐", "调式", f"✓ {key} (conf={key_conf:.2f})", False))
    else:
        results.append(("音乐", "调式", "⚠ 未检测到", strict))

    if not style_prompt or not style_prompt.exists():
        return
    sp = style_prompt.read_text()
    m = re.search(r'(\d{2,3})(?:\s*-\s*\d{2,3})?\s*BPM', sp, re.IGNORECASE)
    if m and bpm:
        expected = int(m.group(1))
        diff = abs(int(bpm) - expected)
        if diff <= 5:
            results.append(("音乐", "BPM 一致", f"✓ {int(bpm)} ≈ {expected} (±{diff})", False))
        else:
            results.append(("音乐", "BPM 一致", f"⚠ 期望 ~{expected}，实际 {int(bpm)}（差 {diff}）", strict))


def check_lyrics(p: Path, results: list, strict: bool):
    if not p.exists():
        results.append(("歌词", "存在性", "✗ 缺失 upload/lyrics.txt", True))
        return
    data = p.read_bytes()
    size = len(data)
    if size > REQ["lyrics"]["max_bytes"]:
        results.append(("歌词", "大小", f"✗ {size} > 1MB", True))
    else:
        results.append(("歌词", "大小", f"✓ {size} B", False))
    try:
        text = data.decode("utf-8")
        results.append(("歌词", "编码", "✓ UTF-8", False))
    except UnicodeDecodeError:
        results.append(("歌词", "编码", "✗ 非 UTF-8", True))
        return
    lines = [ln for ln in text.splitlines() if ln.strip()]
    results.append(("歌词", "断句换行", f"✓ {len(lines)} 句独立成行", False))
    for pat in REQ["lyrics"]["forbidden_tokens"]:
        if re.search(pat, text):
            results.append(("歌词", "标签", f"✗ 含禁止标签（{pat}）", True))
            break
    else:
        results.append(("歌词", "标签", "✓ 无结构/时间轴标签", False))


def check_cover(p: Path, results: list, strict: bool):
    if not p.exists():
        results.append(("封面", "存在性", "✗ 缺失 upload/图片.png", True))
        return
    size = p.stat().st_size
    if size > REQ["cover"]["max_bytes"]:
        results.append(("封面", "大小", f"✗ {size // 1024 // 1024}MB > 10MB", True))
    else:
        results.append(("封面", "大小", f"✓ {size // 1024} KB", False))
    try:
        m = get_image_meta(p)
    except Exception as e:
        results.append(("封面", "元数据", f"✗ sips 失败：{e}", True))
        return
    fmt_real = m["format"]
    ext = p.suffix.lstrip(".").lower()
    if ext not in REQ["cover"]["formats"] and fmt_real not in REQ["cover"]["formats"]:
        results.append(("封面", "格式", f"✗ ext={ext} 实际={fmt_real}", True))
    else:
        results.append(("封面", "格式", f"✓ ext={ext} 实际={fmt_real or ext}", False))
    if m["w"] < REQ["cover"]["min_dim"] or m["h"] < REQ["cover"]["min_dim"]:
        results.append(("封面", "分辨率", f"✗ {m['w']}×{m['h']} < 1550×1550", True))
    else:
        results.append(("封面", "分辨率", f"✓ {m['w']}×{m['h']}", False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("song_dir")
    ap.add_argument("--strict", action="store_true", help="警告也视为失败")
    args = ap.parse_args()

    song_dir = Path(args.song_dir).resolve()
    upload = song_dir / "upload"
    if not upload.exists():
        sys.exit(f"目录不存在: {upload}")

    results = []
    audio_path = find_upload_audio(song_dir)
    check_audio(audio_path, results, args.strict)
    check_audio_quality(audio_path, results, args.strict)
    check_musical(audio_path, song_dir / "source" / "style_prompt.txt", results, args.strict)
    check_lyrics(upload / "lyrics.txt", results, args.strict)
    check_cover(upload / "图片.png", results, args.strict)

    fail = warn = ok = 0
    print(f"\n=== 验收报告：{song_dir.name} ===\n")
    print(f"{'分类':<6} {'项目':<10} {'结果':<40} {'级别'}")
    print("-" * 70)
    for cat, item, msg, is_fail in results:
        level = "FAIL" if is_fail else ("WARN" if "\u26a0" in msg else "OK")
        if is_fail:
            fail += 1
        elif "\u26a0" in msg:
            warn += 1
        else:
            ok += 1
        print(f"{cat:<6} {item:<10} {msg:<40} {level}")
    print("-" * 70)
    print(f"OK: {ok}  WARN: {warn}  FAIL: {fail}")

    print("\n=== 附加文件检查（5 文件交付铁律 · v2: 用户引用布局）===")
    # 2026-07-10 起的 5 文件布局：wav 文件在根，文本/封面在 upload/
    expected = {
        "v1.wav":  song_dir / f"{song_dir.name}_v1.wav",
        "v2.wav":  song_dir / f"{song_dir.name}_v2.wav",
        "lyrics.txt":          song_dir / "upload" / "lyrics.txt",
        "submission.md":       song_dir / "upload" / "submission.md",
        "upload/图片.png":     song_dir / "upload" / "图片.png",
    }
    for name, path in expected.items():
        if path.exists():
            print(f"  ✓ {name} ({path.stat().st_size} B)")
        else:
            print(f"  ⚠ 缺失 {name}（5 文件交付标准）")

    if fail > 0:
        sys.exit(1)
    if args.strict and warn > 0:
        sys.exit(2)
    print("\n\u2705 全部通过")


if __name__ == "__main__":
    main()
