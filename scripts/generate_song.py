#!/usr/bin/env python3
"""
Suno AI 歌曲生成脚本（KIE API，V5_5）

输入：source/brief.txt + source/lyrics.txt + source/style_prompt.txt
输出（5 文件交付标准 · 2026-07-10 起）：
  - <歌名>_v1.wav + <歌名>_v2.wav  (主用 + 备选音频)
  - lyrics.txt                      (根目录纯歌词，无结构标签)
  - submission.md                   (上传表单填写信息)
  - upload/图片.png                 (封面 1550×1550 PNG)
不输出 mp3 / cover_1440.png / README.md / CHECKLIST.md / 根 submission.md

音频：默认 wav (44.1kHz / 16bit / 双声道，ffmpeg 从 KIE mp3 转码，母带 -14 LUFS / TP -0.5 / LRA 11)。
      传 --audio-format mp3 可保持 mp3，但 mp3 仍在 source/ 不算交付文件。
      + source/task_record.json（内部审计用）

用法：
  export $(grep -v '^#' ../.env | xargs)
  python3 scripts/generate_song.py --song 不屈
  python3 scripts/generate_song.py --song 夏夜 --upload-only   # 只整理目录，不重新生成
  python3 scripts/generate_song.py --song 新歌 --lyrics source/new.txt --style source/style.txt

API Key 必须通过 KIE_API_KEY 环境变量传入（已在 .env）；绝不在代码 / 日志中硬编码。
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://api.kie.ai/api/v1/generate"
RECORD_URL = "https://api.kie.ai/api/v1/generate/record-info"
MODEL = "V5_5"  # 禁用 V4（style 限 200 字符）
POLL_INTERVAL = 15
POLL_TIMEOUT = 600



def _curl(method: str, url: str, headers: dict = None, json_body: dict = None,
          out_path: str = None, timeout: int = 30) -> tuple:
    """curl wrapper. Returns (returncode, stdout_text_or_path, stderr_text)."""
    cmd = ["curl", "-sS", "-X", method, "--max-time", str(timeout)]
    for k, v in (headers or {}).items():
        cmd += ["-H", f"{k}: {v}"]
    if json_body is not None:
        cmd += ["-H", "Content-Type: application/json", "-d", json.dumps(json_body, ensure_ascii=False)]
    if out_path:
        cmd += ["-o", out_path]
    cmd.append(url)
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, (out_path if out_path else p.stdout), p.stderr


def _curl_get_json(url: str, headers: dict = None, timeout: int = 30) -> dict:
    """GET 并 parse JSON。失败返空 dict。"""
    rc, out, err = _curl("GET", url, headers=headers, timeout=timeout)
    if rc != 0:
        raise RuntimeError(f"curl GET failed rc={rc}: {err[:200]}")
    return json.loads(out) if out else {}


def _curl_post_json(url: str, headers: dict = None, body: dict = None, timeout: int = 30) -> dict:
    """POST JSON 并 parse 响应。"""
    rc, out, err = _curl("POST", url, headers=headers, json_body=body, timeout=timeout)
    if rc != 0:
        raise RuntimeError(f"curl POST failed rc={rc}: {err[:200]}")
    return json.loads(out) if out else {}


def _curl_download(url: str, out_path: str, referer: str = None, timeout: int = 120) -> bool:
    """下载文件（curl + 浏览器 UA 优先；requests 兜底用于 tempfile.aiquickdraw.com）。

    2026-07-09 光辉之翼实测：纯 curl 会被 aiquickdraw reset；UA 头补全后 4/4 成功。
    """
    headers_ua = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
    cmd = [
        "curl", "-sSL", "--max-time", str(timeout),
        "-H", f"User-Agent: {headers_ua}",
        "-o", out_path,
    ]
    if referer:
        cmd += ["-H", f"Referer: {referer}"]
    cmd.append(url)
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode == 0 and Path(out_path).exists() and Path(out_path).stat().st_size > 0:
        return True
    # 第二道：Python requests 兜底
    try:
        req_headers = {"User-Agent": headers_ua, "Accept": "*/*"}
        if referer:
            req_headers["Referer"] = referer
        with requests.get(url, headers=req_headers, timeout=180, stream=True) as r:
            r.raise_for_status()
            with open(out_path, "wb") as f:
                for chunk in r.iter_content(chunk_size=64 * 1024):
                    f.write(chunk)
        return Path(out_path).exists() and Path(out_path).stat().st_size > 0
    except Exception as e:
        print(f"  requests 兜底失败 {url[:60]}: {e}")
        return False



def load_key() -> str:
    key = os.environ.get("KIE_API_KEY", "")
    if not key:
        for p in [ROOT / ".env", Path.cwd() / ".env"]:
            if p.exists():
                for line in p.read_text(encoding="utf-8").splitlines():
                    if line.startswith("KIE_API_KEY="):
                        key = line.split("=", 1)[1].strip()
                        break
            if key:
                break
    if not key:
        sys.exit("错误：未找到 KIE_API_KEY。请在 .env 中配置。")
    return key


def headers(key: str) -> dict:
    return {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}


def submit(key: str, title: str, prompt: str, style: str, vocal_gender: str = "m") -> str:
    payload = {
        "customMode": True,
        "instrumental": False,
        "model": MODEL,
        "style": style,
        "title": title,
        "prompt": prompt,
        "vocalGender": vocal_gender,
        "callBackUrl": "http://127.0.0.1:9876/kie",  # 本地收不到，但服务器强制要
    }
    data = _curl_post_json(BASE_URL, headers=headers(key), body=payload, timeout=30)
    if data.get("code") != 200:
        sys.exit(f"提交失败: {data}")
    task_id = data["data"]["taskId"]
    print(f"[{int(time.time()) % 10000}] 提交成功 taskId={task_id}")
    return task_id


def poll(key: str, task_id: str) -> dict:
    url = f"{RECORD_URL}?taskId={task_id}"
    start = time.time()
    while time.time() - start < POLL_TIMEOUT:
        time.sleep(POLL_INTERVAL)
        elapsed = int(time.time() - start)
        try:
            r = requests.get(url, headers=headers(key), timeout=20)
            data = r.json() or {}
            d = data.get("data") or {}
            status = (d.get("status") or "")
            resp = d.get("response") or {}
            suno = resp.get("sunoData") or []
            print(f"[{elapsed}s] status={status} has_audio={bool(suno)}")
            if status == "SUCCESS" and suno:
                return data
            if "FAILED" in status or status == "SENSITIVE_WORD_ERROR":
                err = d.get("errorMessage") or ""
                sys.exit(f"生成失败: {status} {err}")
        except Exception as e:
            print(f"[{elapsed}s] 轮询异常: {e}")
    sys.exit(f"轮询超时（{POLL_TIMEOUT}s）")


def download(url: str, out: Path, referer: str = None) -> bool:
    try:
        return _curl_download(str(url), str(out), referer=referer, timeout=120)
    except Exception as e:
        print(f"  下载失败 {url[:60]}: {e}")
        return False


def fetch_variants(key: str, data: dict, song_dir: Path) -> list:
    suno_data = ((data or {}).get("data") or {}).get("response", {}).get("sunoData") or []
    results = []
    for i, clip in enumerate(suno_data, 1):
        title = clip.get("title", song_dir.name)
        dur = clip.get("duration", 0)
        # 音频：sourceStreamAudioUrl 优先，失败回退 audioUrl + Referer
        audio_url = clip.get("sourceStreamAudioUrl") or clip.get("audioUrl")
        mp3 = song_dir / f"{title}_v{i}.mp3"
        ok = download(audio_url, mp3)
        if not ok and clip.get("audioUrl"):
            ok = download(clip["audioUrl"], mp3, referer="https://kie.ai/")
        if not ok:
            print(f"  v{i} 音频下载失败，跳过")
            continue
        # 封面（默认 360x360）下到 source/
        img_url = clip.get("sourceImageUrl") or clip.get("imageUrl")
        png = song_dir / "source" / f"cover_v{i}.png"
        if img_url:
            if not download(img_url, png):
                download(img_url, png, referer="https://kie.ai/")
        results.append({"i": i, "title": title, "duration": dur, "mp3": mp3, "cover": png})
        # 同时生成 v1.wav / v2.wav（交付必须含）
        wav = song_dir / f"{title}_v{i}.wav"
        if convert_to_wav(mp3, wav):
            print(f"  ✓ {wav.name} ({wav.stat().st_size // 1024} KB)")
        else:
            print(f"  ⚠ {wav.name} 生成失败（ffmpeg 不可用）")
        print(f"  ✓ v{i}: {mp3.name} ({mp3.stat().st_size // 1024} KB, {dur}s)")
    return results


def clean_lyrics(prompt: str) -> str:
    """去掉 [Verse]/[Chorus]/[Bridge]/[Pre-Chorus]/[Outro]/[End] 等结构标签，按句换行。"""
    out = []
    for line in prompt.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("[") and s.endswith("]"):
            continue
        out.append(s)
    return "\n".join(out) + "\n"


def convert_to_wav(src: Path, dst: Path) -> bool:
    """ffmpeg mp3 -> wav。wav 必须 16bit/44100Hz/双声道才满足番茄硬要求。"""
    if not src.exists():
        return False
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(src), "-ac", "2", "-ar", "44100", "-sample_fmt", "s16", str(dst)],
            check=True, capture_output=True,
        )
        return dst.exists() and dst.stat().st_size > 0
    except subprocess.CalledProcessError as e:
        print(f"  ffmpeg 转 wav 失败: {e.stderr.decode(errors='replace')[:300]}")
        return False
    except FileNotFoundError:
        print("  ffmpeg 不可用；请安装 ffmpeg 后重跑")
        return False

def master_audio(src: Path, dst: Path, target_lufs: float = -14.0, true_peak: float = -1.0) -> bool:
    """响度归一（EBU R128 loudnorm）+ 峰值限制（loudnorm TP 自带）。

    输出保持 16bit/44100Hz/双声道，仍然满足番茄硬要求；同时把响度拉到 -14 LUFS 达到 Spotify 标准。

    注意（2026-07-03 两点半的高架桥发现）：
    - ffmpeg 8.x 已废弃 alimiter filter
    - src == dst 写入偶发失败（读+写同一文件竞态）
    修复：去掉 alimiter + 强制走临时文件再 rename。详见 llm-wiki/suno/后期母带处理.md。
    """
    if not src.exists():
        return False
    import tempfile
    tmp = Path(tempfile.mkstemp(suffix=".wav", prefix="master_")[1])
    try:
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(src),
                "-af", f"loudnorm=I={target_lufs}:TP={true_peak}:LRA=11",
                "-ar", "44100", "-ac", "2", "-sample_fmt", "s16",
                str(tmp),
            ],
            check=True, capture_output=True,
        )
        if tmp.exists() and tmp.stat().st_size > 0:
            import shutil
            shutil.move(str(tmp), str(dst))
            return dst.exists() and dst.stat().st_size > 0
        return False
    except subprocess.CalledProcessError as e:
        print(f"  ffmpeg 母带失败: {e.stderr.decode(errors='replace')[:300]}")
        if tmp.exists():
            tmp.unlink()
        return False
    except FileNotFoundError:
        print("  ffmpeg 不可用；请安装 ffmpeg 后重跑")
        if tmp.exists():
            tmp.unlink()
        return False


def upgrade_cover(src: Path, dst: Path) -> bool:
    """sips 升采样 360 -> 1550（封面交付分辨率 1550×1550）。"""
    if not src.exists():
        return False
    try:
        subprocess.run(
            ["sips", "-z", "1550", "1550", str(src), "--out", str(dst)],
            check=True, capture_output=True,
        )
        return dst.exists()
    except subprocess.CalledProcessError as e:
        print(f"  sips 失败: {e.stderr.decode(errors='replace')}")
        return False
    except FileNotFoundError:
        print("  sips 不可用（需要 macOS）；跳过封面升采样")
        return False


def build_submission(song_dir: Path, title: str, v1_duration: float, upload_audio_name: str = None) -> str:
    # 2026-07-10 起：默认指向 <歌名>_v1.wav（5 文件交付铁律）
    return f"""# 番茄音频创作平台 — 上传信息

> 《{title}》上传播放时填写的表单信息和文件清单。

## 基本信息

| 字段 | 填写内容 |
|------|---------|
| 歌曲名称 | {title} |
| 歌曲时长 | {int(v1_duration // 60)}:{v1_duration % 60:05.2f}（v1 主用） |
| 风格 |  |
| 主题标签 |  |
| 目标平台 | 番茄音乐、抖音、B站 |
| 情感分类 |  |

## 文件清单

| 文件 | 路径 | 大小 | 规格 |
|------|------|------|------|
| 音频 | {upload_audio_name} |  | wav / 16bit / 44.1kHz / 立体声 |
| 歌词 | lyrics.txt |  | UTF-8 TXT / 纯歌词 / 无结构标签 |
| 封面 | upload/图片.png |  | PNG 1550×1550 / ≤10MB |
| 歌曲名称 | {title} | — | |

## 抖音上传要点

- **前 3 秒吸引力**：（填入副歌钩子片段）
- **封面文字**：建议加歌名两字
- **话题标签**：（按歌曲主题填）
- **简介建议**：（一句话写给听众）

## B 站上传要点

- **标题**：（按歌曲定位写）
- **话题**：（按歌曲主题填）
- **视频建议**：（配合歌词字幕的画面）

## 审核注意事项

- 歌词已通过敏感词自查
- 音频为原创作品，KIE AI {MODEL}（chirp-fenix）生成
- 封面不含第三方版权元素
- 标题、简介中避免绝对化用词

## 上传步骤

1. 登录番茄音频创作中心 https://www.novelfm.com/creator/music/home
2. 点击「创建作品」
3. 填写基本信息（见上表）
4. 上传音频、歌词、封面三个文件
5. 提交审核
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--song", required=True, help="歌曲目录名（在 output/ 下）")
    ap.add_argument("--lyrics", help="歌词源文件路径，默认 source/lyrics.txt")
    ap.add_argument("--style", help="Style Prompt 源文件路径，默认 source/style_prompt.txt")
    ap.add_argument("--upload-only", action="store_true", help="只整理 upload/ 目录，不重新生成")
    ap.add_argument("--upload-mp3", help="指定上传音频源，默认 <song>_v1.mp3")
    ap.add_argument("--task-id", help="只轮询+下载+整理，不重新提交（用于补救已存在 taskId）")
    ap.add_argument("--audio-format", choices=["wav", "mp3"], default="wav",
                    help="上传音频格式：wav（默认，番茄硬要求满足）或 mp3。wav 由 ffmpeg 从 KIE 下载的 mp3 转码得到。")
    ap.add_argument("--no-master", action="store_true", default=False,
                    help="跳过母带处理（响度归一 + 限制器）。默认 False = 走母带，达到 -14 LUFS Spotify 标准。")
    ap.add_argument("--vocal-gender", choices=["m", "f"], default="m",
                    help="人声性别：m=男（默认）/ f=女。传 f 给女声歌（如戏腔/古风女声）")
    args = ap.parse_args()

    song_dir = ROOT / "output" / args.song
    source_dir = song_dir / "source"
    upload_dir = song_dir / "upload"
    source_dir.mkdir(parents=True, exist_ok=True)
    upload_dir.mkdir(parents=True, exist_ok=True)

    title = args.song
    for line in (source_dir / "brief.txt").read_text(encoding="utf-8").splitlines():
        if "歌曲名称" in line and "】" in line:
            title = line.split("】", 1)[1].strip()
            break

    # 不管是首次生成还是补救，都要把 prompt/style 读出来备用（task_record.json 要用）
    prompt = (args.lyrics and Path(args.lyrics).read_text(encoding="utf-8")) or (source_dir / "lyrics.txt").read_text(encoding="utf-8")
    style = (args.style and Path(args.style).read_text(encoding="utf-8")) or (source_dir / "style_prompt.txt").read_text(encoding="utf-8")

    if not args.upload_only:
        if not args.task_id:
            key = load_key()
            print(f"=== 开始生成《{title}》 ===")
            args.task_id = submit(key, title, prompt, style, args.vocal_gender)
        else:
            key = load_key()
            print(f"=== 补救模式：只轮询 taskId={args.task_id} ===")
        data = poll(key, args.task_id)
        variants = fetch_variants(key, data, song_dir)
        if not variants:
            sys.exit("没有拿到任何变体")
        record = {
            "song": title,
            "created_at": datetime.now().isoformat(),
            "model": MODEL,
            "request": {
                "url": BASE_URL,
                "method": "POST",
                "payload": {
                    "customMode": True, "instrumental": False, "model": MODEL,
                    "style": style, "title": title, "prompt": prompt,
                    "vocalGender": args.vocal_gender, "callBackUrl": "http://127.0.0.1:9876/kie",
                },
                "headers": {"Authorization": "Bearer ***"},
            },
            "task_id": args.task_id,
            "final_response": data,
            "variants": [
                {"i": v["i"], "title": v["title"], "duration": v["duration"], "mp3": v["mp3"].name}
                for v in variants
            ],
        }
        (source_dir / "task_record.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  ✓ task_record.json 已保存")

    print(f"=== 整理 upload/ 目录 ===")
    fmt = args.audio_format  # 默认 wav
    main_upload_audio = None

    # v1.wav：母带后写入 upload/歌曲名_v1.wav
    v1_mp3_candidates = [song_dir / f"{args.song}_v1.mp3", source_dir / f"{args.song}_v1.mp3"]
    v1_mp3 = next((p for p in v1_mp3_candidates if p.exists()), None)
    if v1_mp3 and v1_mp3.exists():
        target_v1 = upload_dir / f"{args.song}_v1.wav"
        if fmt == "wav":
            if not convert_to_wav(v1_mp3, target_v1):
                print(f"  ! v1 wav 转码失败，回退 mp3")
                target_v1 = upload_dir / f"{args.song}_v1.mp3"
                shutil.copy2(v1_mp3, target_v1)
        else:
            target_v1 = upload_dir / f"{args.song}_v1.mp3"
            shutil.copy2(v1_mp3, target_v1)
        print(f"  ✓ {target_v1.name} ({target_v1.stat().st_size // 1024} KB, 母带前)")

        # 母带处理（默认开启，仅 wav）
        if fmt == "wav" and not args.no_master and target_v1.suffix == ".wav":
            pre_master = source_dir / f"{args.song}_v1_pre_master.wav"
            shutil.copy2(target_v1, pre_master)
            print(f"  · 母带前快照: source/{pre_master.name}")
            if master_audio(target_v1, target_v1):
                print(f"  ✓ {target_v1.name} (母带后 {target_v1.stat().st_size // 1024} KB, -14 LUFS)")
            else:
                print("  ! 母带失败，保留母带前版本")
        main_upload_audio = target_v1

    # v2.wav：母带后写入 upload/歌曲名_v2.wav
    v2_mp3_candidates = [song_dir / f"{args.song}_v2.mp3", source_dir / f"{args.song}_v2.mp3"]
    v2_mp3 = next((p for p in v2_mp3_candidates if p.exists()), None)
    if v2_mp3 and v2_mp3.exists():
        target_v2 = upload_dir / f"{args.song}_v2.wav"
        if fmt == "wav":
            if not convert_to_wav(v2_mp3, target_v2):
                print(f"  ! v2 wav 转码失败，回退 mp3")
                target_v2 = upload_dir / f"{args.song}_v2.mp3"
                shutil.copy2(v2_mp3, target_v2)
        else:
            target_v2 = upload_dir / f"{args.song}_v2.mp3"
            shutil.copy2(v2_mp3, target_v2)
        print(f"  ✓ {target_v2.name} ({target_v2.stat().st_size // 1024} KB)")

        if fmt == "wav" and not args.no_master and target_v2.suffix == ".wav":
            if master_audio(target_v2, target_v2):
                print(f"  ✓ {target_v2.name} (母带后 {target_v2.stat().st_size // 1024} KB, -14 LUFS)")
            else:
                print("  ! v2 母带失败")

    src_lyrics = source_dir / "lyrics.txt"
    if src_lyrics.exists():
        cleaned = clean_lyrics(src_lyrics.read_text(encoding="utf-8"))
        # 2026-07-10 起：lyrics.txt 改为根目录（5 文件交付铁律）
        (upload_dir / "lyrics.txt").write_text(cleaned, encoding="utf-8")
        print(f"  ✓ lyrics.txt（{len(cleaned.splitlines())} 行，upload/）")

    cover_src = source_dir / "cover_v1.png"
    # 2026-07-10 起：封面文件名从 cover_1440.png 改为「图片.png」(5 文件交付铁律)
    cover_dst = upload_dir / "图片.png"
    if upgrade_cover(cover_src, cover_dst):
        print(f"  ✓ 图片.png ({cover_dst.stat().st_size // 1024} KB)")

    try:
        if main_upload_audio:
            ff = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(main_upload_audio)],
                capture_output=True, text=True, check=True,
            )
            v1_dur = float(ff.stdout.strip() or 0)
        else:
            v1_dur = 0.0
    except Exception:
        v1_dur = 0.0

    sub = upload_dir / "submission.md"
    if not sub.exists():
        upload_audio_name = main_upload_audio.name if main_upload_audio else f"{args.song}_v1.{fmt}"
        sub.write_text(build_submission(song_dir, args.song, v1_dur, upload_audio_name), encoding="utf-8")
        print(f"  ✓ submission.md（upload/，模板请按歌曲填字段）")

    print(f"=== 验收 ===")
    rc = subprocess.run([sys.executable, str(ROOT / "scripts" / "verify_delivery.py"), str(song_dir)]).returncode
    sys.exit(rc)


if __name__ == "__main__":
    main()
