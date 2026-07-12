---
title: 分步生成工作流（instrumental → 人声）
description: 先生成纯音乐选风格，再用风格锚定生成人声版
---

# 分步生成工作流（instrumental → 人声）

> **适用场景**：你想先确定音乐风格/情绪，再填词生成人声版。
> **核心工具**：Suno Custom Mode 的 `instrumental=True` 参数 + KIE API。

---

## 一、原理

Suno Custom Mode 在 `instrumental=True` 时只生成纯音乐伴奏，返回的 `tags` 字段包含它用的完整风格描述——这就是我们想要的"风格锚点"。

```
instrumental=True  →  纯音乐  →  返回 tags（风格描述）
                                          ↓
                                    你选一个喜欢的
                                          ↓
instrumental=False + 你的歌词 + 该 tags  →  人声版
```

**优势**：
- 先听情绪/节奏，再决定要不要填词
- 风格锚定比"写 prompt → 撞运气"更准
- 节省重跑次数

**局限**：
- 两次生成独立，时长可能差几秒（±10s 内正常）
- 选中的 style 里的 vocal 描述（如 "male baritone"）对 vocal 版不一定适用，需要调整

---

## 二、生成命令

### Step 1：批量生成 3 个纯音乐变体

```bash
# 变体 A：流行抒情风
python3 scripts/generate_instrumental.py \
  --title "歌曲名_A" \
  --style "Chinese pop ballad, piano-led, emotional, cinematic, 80 BPM" \
  --out output/歌曲名/source/instrumental_A.mp3

# 变体 B：摇滚力量风
python3 scripts/generate_instrumental.py \
  --title "歌曲名_B" \
  --style "Hard rock, driving drums, electric guitars, anthemic, 110 BPM" \
  --out output/歌曲名/source/instrumental_B.mp3

# 变体 C：民谣故事风
python3 scripts/generate_instrumental.py \
  --title "歌曲名_C" \
  --style "Folk, acoustic guitar, storytelling, warm, 78 BPM" \
  --out output/歌曲名/source/instrumental_C.mp3
```

### Step 2：听，选一个

你听 `instrumental_A.mp3` / `instrumental_B.mp3` / `instrumental_C.mp3`，选最喜欢的。

### Step 3：用选中的 style 生成人声版

从 `output/歌曲名/source/task_record_instrumental_*.json` 里读 `tags` 字段，填入 style prompt：

```bash
python3 scripts/generate_song.py --song 歌曲名 \
  --lyrics output/歌曲名/source/lyrics.txt \
  --style output/歌曲名/source/style_from_instrumental.txt
```

---

## 三、脚本说明

### `generate_instrumental.py`

| 参数 | 说明 |
|------|------|
| `--title` | 生成的标题（用于 KIE 任务名）|
| `--style` | 风格描述（可简略，Suno 会扩展）|
| `--out` | 输出路径（.mp3）|
| `--task-id` | 只轮询，不提交（补救模式）|

**输出**：
- `.mp3` 纯音乐文件
- `task_record_instrumental_*.json`（含 `tags` 字段，供 Step 3 使用）

### 从 task_record 提取 style 供人声版用

```python
import json

# 读 instrumental 的 task_record
tr = json.load(open('output/歌曲名/source/task_record_instrumental_A.json'))
tags = tr['final_response']['data']['clips'][0]['tags']

# tags 里可能有 vocal 描述（如 "male baritone"），删掉换成你想要的
vocal_replacement = "male tenor, emotional delivery"
tags_clean = # 去掉 tags 里的 vocal 描述，加上新的

# 写成人声版 style_prompt
style_for_vocal = tags_clean + f"\nVocals: {vocal_replacement}"
open('output/歌曲名/source/style_from_instrumental.txt', 'w').write(style_for_vocal)
```

---

## 四、注意事项

1. **instrumental=True 只能生成纯音乐**，时长 2-4 分钟随机
2. **Suno 返回的 tags 是它内部用的风格标签**，准确但不一定完整，vocal 版生成时建议补上 `Vocals:` 描述
3. **同一 style 两次生成可能略有差异**（时长/副歌结构），这是 Suno 的随机性
4. **适用于所有流派**：instrumental 风一样可以先跑，再填词
