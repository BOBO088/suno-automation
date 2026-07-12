"""根据 variants_ranking.json 生成 experiment_report.md。

用法：
  python3 scripts/build_experiment_report.py --song <song_dir_name>

读取：
  output/<song>/variants/variants_ranking.json（rank/score/notes 必填）

写出：
  output/<song>/variants/experiment_report.md（含排名、实测 BPM/调式、用户笔记）
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def get_bpm_key(audio_path: Path) -> dict:
    """复用 chord-bpm-key-analyzer skill 测 BPM/调式。"""
    skill = ROOT / "skills" / "chord-bpm-key-analyzer" / "scripts" / "analyze.py"
    if not skill.exists() or not audio_path.exists():
        return {}
    try:
        proc = subprocess.run(
            ["python3", str(skill), str(audio_path), "--section", "full"],
            capture_output=True, text=True, timeout=120,
        )
        if proc.returncode != 0:
            return {}
        raw = proc.stdout
        s, e = raw.find("{"), raw.rfind("}")
        if s < 0 or e <= s:
            return {}
        return json.loads(raw[s:e + 1])
    except Exception:
        return {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--song", required=True)
    args = ap.parse_args()

    variants_dir = ROOT / "output" / args.song / "variants"
    ranking_path = variants_dir / "variants_ranking.json"
    if not ranking_path.exists():
        sys.exit(f"缺失: {ranking_path}")
    ranking = json.loads(ranking_path.read_text(encoding="utf-8"))

    rows = []
    for v in ranking["variants"]:
        name = v["name"]
        v1 = ROOT / "output" / args.song / "variants" / name / f"{args.song}_v1.mp3"
        meta = get_bpm_key(v1) if v1.exists() else {}
        rows.append({
            **v,
            "bpm": meta.get("bpm"),
            "key": meta.get("key"),
            "bpm_confidence": meta.get("bpm_confidence"),
            "key_confidence": meta.get("key_confidence"),
        })

    ranked = [r for r in rows if r["rank"] is not None]
    ranked.sort(key=lambda r: r["rank"])
    winner = ranked[0] if ranked else None

    lines = [
        f"# A/B 实验报告：{args.song}",
        "",
        f"- 实验日期：{ranking['created_at']}",
        f"- 变体数：{len(rows)}",
        "",
        "## 1. 排名",
        "",
        "| 排名 | 变体 | 分数 | BPM | 调式 | task_id |",
        "|---|---|---|---|---|---|",
    ]
    for r in ranked:
        lines.append(f"| {r['rank']} | {r['name']} | {r['score']} | "
                     f"{r['bpm'] or '-'} | {r['key'] or '-'} | `{r['task_id'][:12]}…` |")

    if winner:
        lines += [
            "",
            f"## 2. 胜出者：**{winner['name']}**",
            "",
            f"**用户笔记**：{winner['notes'] or '（未填）'}",
            "",
            "## 3. Style Prompt 对比",
            "",
        ]
        for r in ranked:
            style_file = ROOT / r["style_prompt_file"]
            content = style_file.read_text(encoding="utf-8") if style_file.exists() else "（文件不存在）"
            lines += [
                f"### {r['name']}（rank {r['rank']}, score {r['score']}）",
                "",
                "```",
                content[:800] + ("…" if len(content) > 800 else ""),
                "```",
                "",
            ]

        lines += [
            "## 4. 实测 BPM/调式",
            "",
            "| 变体 | 实际 BPM | 调式 | conf (BPM/key) |",
            "|---|---|---|---|",
        ]
        for r in ranked:
            lines.append(f"| {r['name']} | {r['bpm'] or '-'} | {r['key'] or '-'} | "
                         f"{r['bpm_confidence'] or 0:.2f} / {r['key_confidence'] or 0:.2f} |")

        lines += [
            "",
            "## 5. 后续动作",
            "",
            f"- [ ] 选定胜出者（**{winner['name']}**）作为主交付",
            f"- [ ] 把胜出者的 style_prompt 沉淀到 `llm-wiki/suno/风格提示词模板库.md`",
            f"- [ ] 胜出者的 source 同步到 `output/{args.song}/source/`（决定主线）",
            "",
        ]
    else:
        lines += [
            "",
            "## 2. 尚未排名",
            "",
            "请编辑 `variants_ranking.json` 填 rank / score / notes 后再跑本脚本。",
            "",
        ]

    out = variants_dir / "experiment_report.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"=== 报告已写: {out} ===")


if __name__ == "__main__":
    main()
