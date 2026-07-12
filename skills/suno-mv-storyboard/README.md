# Suno MV Skills (storyboard + render)

把 `output/<歌名>/` 里的成品歌自动转成歌词内容驱动的 MV MP4。

## 两个 skill 的分工

| Skill | 触发词 | 输出 |
|---|---|---|
| `suno-mv-storyboard` | 做 MV / 出分镜 / 歌词内容做 MV | `output/<歌>/mv/storyboard.json` |
| `suno-mv-render` | 出 MV / 渲染 MV / 出视频 | `output/<歌>/mv/<歌>_mv_<aspect>.mp4` |

通常用法:先 `suno-mv-storyboard` → 人审分镜 → 再 `suno-mv-render`。

## 完整工作流(给 agent 看的)

```
suno 自动化/output/<歌>/source/  (已有: lyrics.txt + style_prompt.txt + cover_*.png)
                            ↓
              [suno-mv-storyboard]  agent 自己读歌词+风格+brief,出分镜表
                            ↓
        output/<歌>/mv/storyboard.json  ← 这里停下来让人审
                            ↓
              [suno-mv-render]  跑两个 Python 脚本
                            ↓
          align_lyrics.py (Whisper 对齐 或 结构回退)
                            ↓
            timing.json (每句歌词的 start/end)
                            ↓
        render_mv.py (PIL Ken Burns + ffmpeg mux)
                            ↓
                  <歌>_mv_9x16.mp4 / 16x9.mp4
```

## 一次性环境

```bash
# PEP 668 - 系统 Python 是外部管理的,必须用 venv
python3 -m venv "/Users/mima0000/Documents/suno 自动化/.venv-mv"
"/Users/mima0000/Documents/suno 自动化/.venv-mv/bin/pip install" -r \
  "/Users/mima0000/Documents/suno 自动化/skills/suno-mv-render/requirements.txt"
```

第一次跑 Whisper 会下载 ~461MB 模型到 `~/.cache/whisper/`,之后秒跑。

## 单独跑渲染脚本

```bash
VENV="/Users/mima0000/Documents/suno 自动化/.venv-mv/bin/python"
SONG="/Users/mima0000/Documents/suno 自动化/output/不低头"

# Step 1: 歌词对齐(Whisper 优先,失败回退结构)
$VENV /Users/mima0000/Documents/suno 自动化/skills/suno-mv-render/scripts/align_lyrics.py \
  --audio "$SONG/不低头_v2.wav" \
  --lyrics "$SONG/source/lyrics.txt" \
  --out "$SONG/mv/timing.json" \
  --model small --language zh

# Step 2: 渲染 MP4
$VENV /Users/mima0000/Documents/suno 自动化/skills/suno-mv-render/scripts/render_mv.py \
  --storyboard "$SONG/mv/storyboard.json" \
  --timing "$SONG/mv/timing.json" \
  --audio "$SONG/不低头_v2.wav" \
  --cover "$SONG/source/cover_v2.png" \
  --out "$SONG/mv/不低头_mv_9x16.mp4" \
  --aspect 9:16 --fps 30 --crf 22
```

## v1 已知限制(后续升级方向)

| 限制 | v2 升级 |
|---|---|
| 每个分镜都用同一张封面做底图 | 用 `imagegen` 按 `image_prompt` 每镜生成独立图 |
| 只支持静态 + Ken Burns | 接 Kling / Sora / Veo 做 5-8s 视频片段 |
| 中文歌词对齐偶尔错位(尤其快歌/rap) | 用 `--model medium` 或 `--model large-v3` |
| 字幕颜色固定 | storyboard 加 `subtitle_color` 字段,按镜头调 |

## 文件清单

```
~/.codex/skills/suno-mv-storyboard/SKILL.md
~/.codex/skills/suno-mv-render/SKILL.md

/Users/mima0000/Documents/suno 自动化/
├── skills/
│   ├── suno-mv-storyboard/
│   │   ├── prompts/
│   │   │   ├── storyboard_system.md   ← agent 的 system prompt
│   │   │   └── storyboard_user.md     ← agent 的 user prompt 模板
│   │   ├── examples/
│   │   │   └── storyboard.example.json
│   │   └── README.md                   ← 本文件
│   └── suno-mv-render/
│       ├── scripts/
│       │   ├── timing.py               ← 共享 helpers
│       │   ├── align_lyrics.py         ← Whisper 对齐 + 结构回退
│       │   └── render_mv.py            ← PIL 渲染 + ffmpeg mux
│       ├── requirements.txt
│       └── SKILL.md
└── .venv-mv/                           ← PEP 668 隔离环境
```
