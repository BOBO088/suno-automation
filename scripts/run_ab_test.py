"""A/B 实验入口。

用法：
  python3 scripts/run_ab_test.py --song <song_dir_name> \\
      --variants "rock=style_rock.txt,xiqu=style_xiqu.txt"

行为：
  - 在 output/<song>/variants/<name>/ 下复制 source/brief.txt + source/lyrics.txt
  - 把对应 style 文件复制为 source/style_prompt.txt
  - 对每个 variant 调用 generate_song.py 跑一次完整流程（KIE 提交 + 轮询 + 下载 + 母带 + 整理）
  - 写 variants_ranking.json 模板（用户填 rank/score/notes 后跑 build_experiment_report.py 出报告）

注意：
  - 沙盒封了网络 → 实际跑会失败；用户需在本地跑
  - 不修改 generate_song.py 主逻辑
  - 失败变体不会中断后续变体
"""
import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--song", required=True, help="output/ 下的歌曲目录名（不含 output/ 前缀）")
    ap.add_argument("--variants", required=True,
                    help="逗号分隔的 variant_name=style_file_path；style 文件支持绝对路径或 source/<file>")
    ap.add_argument("--upload-only", action="store_true",
                    help="跳过 KIE，只整理现有 variants（用于补救）")
    args = ap.parse_args()

    song_dir = ROOT / "output" / args.song
    src = song_dir / "source"
    if not (src / "brief.txt").exists():
        sys.exit(f"缺失: {src}/brief.txt")
    if not (src / "lyrics.txt").exists():
        sys.exit(f"缺失: {src}/lyrics.txt")

    variants_dir = song_dir / "variants"
    variants_dir.mkdir(parents=True, exist_ok=True)

    pairs = []
    for raw in args.variants.split(","):
        raw = raw.strip()
        if not raw:
            continue
        if "=" not in raw:
            sys.exit(f"--variants 项格式错误（缺 =）：{raw}")
        name, style_path = raw.split("=", 1)
        pairs.append((name.strip(), style_path.strip()))

    if len(pairs) < 2:
        sys.exit(f"--variants 至少 2 个，当前 {len(pairs)}")

    summary = {
        "experiment": args.song,
        "created_at": datetime.now().isoformat(),
        "ranking_filled": False,
        "variants": [],
    }

    for name, style_path in pairs:
        style_file = Path(style_path)
        if not style_file.is_absolute():
            style_file = (src / style_path).resolve()
        if not style_file.exists():
            sys.exit(f"variant style 文件不存在: {style_path} → 解析为 {style_file}")

        v_dir = variants_dir / name
        v_source = v_dir / "source"
        v_source.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / "brief.txt", v_source / "brief.txt")
        shutil.copy2(src / "lyrics.txt", v_source / "lyrics.txt")
        shutil.copy2(style_file, v_source / "style_prompt.txt")

        print(f"\n=== [{name}] style={style_file} ===")
        rc = subprocess.run([
            sys.executable, str(ROOT / "scripts" / "generate_song.py"),
            "--song", f"{args.song}/variants/{name}",
        ]).returncode if not args.upload_only else 0
        print(f"=== [{name}] exit code {rc} ===")

        rec_path = v_source / "task_record.json"
        rec = json.loads(rec_path.read_text(encoding="utf-8")) if rec_path.exists() else {}
        v1 = v_dir / f"{args.song}_v1.mp3"
        v2 = v_dir / f"{args.song}_v2.mp3"
        summary["variants"].append({
            "name": name,
            "style_prompt_file": str(style_file),
            "task_id": rec.get("task_id", ""),
            "v1_mp3_exists": v1.exists(),
            "v2_mp3_exists": v2.exists(),
            "rank": None,
            "score": None,
            "notes": "",
        })

    ranking_path = variants_dir / "variants_ranking.json"
    ranking_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n=== 元数据已写: {ranking_path} ===")
    print("=== 听完后填 rank / score / notes，再跑 build_experiment_report.py 出报告 ===")


if __name__ == "__main__":
    main()
