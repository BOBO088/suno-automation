#!/usr/bin/env python3
"""
Suno 纯音乐生成脚本（KIE API，instrumental=True）

用法：
  python3 scripts/generate_instrumental.py \\
    --title "我的歌_A" \\
    --style "Chinese pop ballad, piano-led, emotional, 80 BPM" \\
    --out output/我的歌/source/instrumental_A.mp3

  python3 scripts/generate_instrumental.py --task-id <id> --out output/我的歌/source/instrumental_A.mp3
  # 补救模式：只轮询已有任务，不重新提交
"""

import argparse, json, os, sys, time, requests, subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://api.kie.ai/api/v1/generate"
RECORD_URL = "https://api.kie.ai/api/v1/generate/record-info"
MODEL = "V5_5"
POLL_INTERVAL = 15
POLL_TIMEOUT = 600


def load_key():
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if line.startswith("KIE_API_KEY="):
                return line.split("=", 1)[1].strip()
    key = os.environ.get("KIE_API_KEY", "")
    if not key:
        print("KIE_API_KEY 未找到，请确保 .env 中有配置")
        sys.exit(1)
    return key


def submit(key, title, style):
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }
    payload = {
        "customMode": True,
        "instrumental": True,
        "model": MODEL,
        "style": style,
        "title": title,
        "vocalGender": "male",
        "callBackUrl": "http://127.0.0.1:9876/kie"
    }
    print(f"[提交] instrumental=True | title={title}")
    resp = requests.post(BASE_URL, headers=headers, json=payload, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    if data.get("code") != 200:
        raise RuntimeError(f"KIE 返回错误: {data}")
    task_id = data["data"]["taskId"]
    print(f"[成功] taskId={task_id}")
    return task_id


def _download(url: str, out_path: Path, referer: str = "https://kie.ai/") -> bool:
    """下载（curl 优先；tempfile.aiquickdraw.com 会 reset，改用 requests + 浏览器 UA 兜底）。

    2026-07-09 光辉之翼实测：curl + Referer 被 aiquickdraw 拒（Connection reset by peer）。
    改用 Python requests + Chrome UA 后 4/4 变体下载成功（3.3-5.0 MB / 148-214s）。
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
        "Referer": referer,
        "Accept": "*/*",
    }
    # 第一道：curl
    cmd = [
        "curl", "-sS", "-X", "GET",
        "-H", f"Referer: {referer}",
        "-H", "User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
        "--max-time", "120",
        "-o", str(out_path),
        url,
    ]
    rc = subprocess.run(cmd).returncode
    if rc == 0 and out_path.exists() and out_path.stat().st_size > 0:
        print(f"[下载] {out_path.name} ({out_path.stat().st_size // 1024} KB) [curl]")
        return True
    # 第二道：Python requests（tempfile.aiquickdraw.com 兜底）
    try:
        with requests.get(url, headers=headers, timeout=180, stream=True) as r:
            r.raise_for_status()
            with open(out_path, "wb") as f:
                for chunk in r.iter_content(chunk_size=64 * 1024):
                    f.write(chunk)
        if out_path.exists() and out_path.stat().st_size > 0:
            print(f"[下载] {out_path.name} ({out_path.stat().st_size // 1024} KB) [requests-UA]")
            return True
    except Exception as e:
        print(f"[requests 兜底失败] {url}: {e}")
    print(f"[下载失败] {url}")
    return False


def poll_and_download(key: str, task_id: str, out_path: Path, record_path: Path):
    headers = {"Authorization": f"Bearer {key}"}
    start = time.time()
    while True:
        elapsed = int(time.time() - start)
        if elapsed > POLL_TIMEOUT:
            raise TimeoutError(f"轮询超时 {POLL_TIMEOUT}s")
        try:
            resp = requests.get(f"{RECORD_URL}?taskId={task_id}", headers=headers, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            if data.get("code") != 200:
                raise RuntimeError(f"轮询返回错误: {data}")
            info = data.get("data") or {}
            status = info.get("status", "PENDING")

            # instrumental 音频路径：info.response.sunoData[].audioUrl
            # 普通模式：info.audioUris 或 info.clips[].audioUrl
            _resp = info.get("response") or {}
            suno_data = _resp.get("sunoData") or []
            audio_u = info.get("audioUris") or []
            clips = info.get("clips") or []

            has_audio = bool(
                (audio_u and len(audio_u) > 0) or
                (clips and len(clips) > 0) or
                (suno_data and bool(suno_data[0].get("audioUrl", "")))
            )
            print(f"[{elapsed}s] status={status} has_audio={has_audio}")
            if status == "SUCCESS" and has_audio:
                break
            if status in ("FAILED", "CANCELLED"):
                raise RuntimeError(f"任务失败: {status}")
        except requests.exceptions.ReadTimeout:
            print("[轮询超时，重试...]")
        time.sleep(POLL_INTERVAL)

    # 取第一个音频
    audio_url = None
    tags = ""
    if suno_data:
        audio_url = suno_data[0].get("audioUrl", "")
        tags = suno_data[0].get("tags", "") or ""
    elif audio_u:
        audio_url = audio_u[0]
    elif clips:
        audio_url = clips[0].get("audioUrl", "")

    if not audio_url:
        sys.exit("没有找到音频URL")

    _download(audio_url, out_path)

    # 保存 task_record
    record = {
        "song": out_path.stem.replace("_instrumental", ""),
        "instrumental": True,
        "created_at": datetime.now().isoformat(),
        "model": MODEL,
        "task_id": task_id,
        "style_input": "",
        "style_tags_from_suno": tags,
        "final_response": {"data": info},
    }
    record_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[记录] → {record_path.name}")

    if tags:
        print(f"[风格 tags]\n{tags}")
        print("\n↑ 人声版生成时，把这段 tags 写入 style_prompt 即可锚定风格。")


def main():
    ap = argparse.ArgumentParser(description="Suno instrumental 纯音乐生成")
    ap.add_argument("--title", required=True, help="歌曲标题（用于 KIE 任务名）")
    ap.add_argument("--style", required=True, help="风格描述")
    ap.add_argument("--out", required=True, help="输出 .mp3 路径")
    ap.add_argument("--task-id", help="只轮询已有任务，不提交新任务")
    args = ap.parse_args()

    key = load_key()
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # task_record 与 out 同目录
    record_path = out_path.with_name(out_path.stem + "_task_record.json")

    if args.task_id:
        print(f"[补救模式] taskId={args.task_id}")
        poll_and_download(key, args.task_id, out_path, record_path)
    else:
        task_id = submit(key, args.title, args.style)
        poll_and_download(key, task_id, out_path, record_path)


if __name__ == "__main__":
    main()
