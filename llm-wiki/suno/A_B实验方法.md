# A/B 实验方法

> 用同一份歌词跑多份 style_prompt，对比产出，沉淀风格发现。

---

## 何时用

| 场景 | 用 A/B | 用普通生成 |
|---|---|---|
| 风格确定，只差交付 | ❌ | ✅ |
| 风格不确定，想验证 2 个方向 | ✅ | ❌ |
| 同一首歌想做"摇滚版"+"抒情版"两个版本 | ✅ | ❌ |
| 只想换歌词，style_prompt 不变 | ❌ | ✅ |

---

## 工作流（4 步）

### 1. 准备目录

```bash
mkdir -p output/<song>/source
# 必填
echo "..." > output/<song>/source/brief.txt
echo "..." > output/<song>/source/lyrics.txt
# N 份 style_prompt
echo "..." > output/<song>/source/style_A.txt
echo "..." > output/<song>/source/style_B.txt
```

`brief.txt` 写明这是 A/B 实验 + 主题。
`lyrics.txt` 共享一份（不写结构标签也可以）。
`style_*.txt` 每个文件只允许改一个维度（genre / instrument / vocal / mood），不然看不出哪个维度起作用。

### 2. 跑

```bash
python3 scripts/run_ab_test.py --song <song> \
    --variants "A=style_A.txt,B=style_B.txt[,C=style_C.txt]"
```

内部行为：
- 把 brief + lyrics + 对应 style 复制到 `output/<song>/variants/<name>/source/`
- 对每个 variant 调用 `generate_song.py` 跑完整流程（KIE 提交 → 轮询 → 下载 → 母带 → 整理）
- 写 `variants/variants_ranking.json` 元数据（task_id / v1/v2 是否生成）

### 3. 听 + 填 ranking

编辑 `output/<song>/variants/variants_ranking.json`：

```json
{
  "variants": [
    {"name": "rock", "rank": 1, "score": 9, "notes": "情绪最到位，黄家驹味道"},
    {"name": "xiqu", "rank": 2, "score": 7, "notes": "戏腔漂亮但太端"}
  ]
}
```

- `rank`: 1=最好；并列就都用同一 rank，notes 注明
- `score`: 1-10
- `notes`: 1-2 句话，沉淀判断依据

### 4. 生成报告

```bash
python3 scripts/build_experiment_report.py --song <song>
```

输出 `output/<song>/variants/experiment_report.md`：
- 排名表（含实测 BPM/调式）
- Style Prompt 对比
- 胜出者 + 用户笔记
- 后续动作清单（沉淀模板、复制主线）

---

## 实验设计原则

1. **每次实验只改一个维度**：genre 或 instrument 或 vocal，否则看不出因果
2. **共享歌词**：必须同一份，否则连歌词优劣都混进来
3. **N=2 起，最多 N=3**：超过 3 个变体耳朵会疲，判断不准
4. **跑两次取最好**：单次 KIE 生成有随机性，rank 1 选出来后可以再 cover 一版挑最强变体
5. **胜出者必沉淀**：report 里的"后续动作"是硬要求，不沉淀 = 实验白做

---

## 故障排除

| 症状 | 原因 | 解决 |
|---|---|---|
| `submit 失败: code != 200` | KIE 配额用完 / 网络断 | 查 `.env` key + 网络 |
| `轮询超时（600s）` | 生成卡住 | 用 `--task-id <taskId>` 重试 |
| `没有拿到任何变体` | KIE 返回空 sunoData | 看 `task_record.json` 的 `final_response` |
| 沙盒里跑不通 | 网络封 | 在沙盒外（用户本地）跑 |

---

## 示范

`output/A_B_demo/` 是示范：
- 主题：凌晨三点的城市
- 维度：genre（rock vs xiqu）
- 共享：brief.txt + lyrics.txt
- 两份：style_rock.txt + style_xiqu.txt

跑完后报告会自动写。

---

## 沉淀路径

实验结束后，把**胜出者**的 style_prompt 沉淀到 `llm-wiki/suno/风格提示词模板库.md`：

```markdown
### <歌名>（rank 1, score X/10, A/B 实验胜出）

适用主题：xxx
情绪：xxx
Vocal：xxx
Instrument：xxx
参考：xxx
BPM 实际：xxx（用户写的 BPM 数字是噪音，参考即可）
Style Prompt（实战版）：
\`\`\`
<完整 style_prompt>
\`\`\`
```

下次类似主题直接用，省一轮 A/B。
