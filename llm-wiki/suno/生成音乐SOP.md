# Suno 音乐生成标准操作流程（SOP）

> 版本：v1.0 | 更新：2026-06-21
> 适用：Suno AI 音乐制作项目

---

## 一、流程总览

```
用户主题/情绪 → 歌词 → Suno风格提示词 → 纯音乐(instrumental) → 下载
                                                          ↓
                                              纯音乐 tags 锚定
                                                          ↓
歌词 + 风格提示词 → Suno生成完整歌曲 → 下载 → 母带 → 验收 → 交付
```

---

## 二、第一步：歌词创作

### 2.1 理解用户需求
- 问清楚主题、情绪、故事
- 确认歌曲要表达的核心意思
- 问清楚人声音色偏好（男声/女声）

### 2.2 歌词结构模板

```
[Intro]
(器乐前奏)

[Verse 1]
叙事铺陈，建立场景，4-8句

[Verse 2]
递进叙事，6-10句

[Pre-Chorus]
情绪蓄力，自问自答或对偶句

[Hook]（副歌/Hook）
情感爆发，记忆钩子，4-8句

[Verse 3]
继续叙事（可选）

[Pre-Chorus]
情绪再蓄力

[Hook]
重复副歌（可加新句）

[Bridge]
转折/哲思，2-4句

[Final Hook]
最终副歌，可加新句，立意拔高

[Outro]
(渐弱/口白)
[End]
```

### 2.3 歌词写作要点
- **3秒钩子**：开场第一句就要抓人（冲突型/场景型/动作型）
- **韵脚节奏**：慢歌疏韵（ai/an/iang），快歌密韵
- **陌生化意象**：把A的属性用在B上
- **Pre-Chorus "可知/知否"对偶**：问句蓄力
- **Hook 4句节奏**：6+5+5+4 字
- **副歌重复加料**：Final Hook 加1句新内容
- **悬空结尾**：反问/沉默，不收死

### 2.4 歌词输出格式
```
[Intro]
(吉他不插电 安静进来)

[Verse 1]
歌词内容

[Hook]
歌词内容

...

[Outro]
(吉他渐弱)
[End]
```

---

## 三、第二步：Suno 风格提示词

### 3.1 标准格式（必须包含乐器）

**格式一：纯关键词列表（逗号分隔）**
乐器必须放在 style prompt 里，参考：
```
emo pop, emo trap, fusion, deep male vocal, emo rap, chicago rap, 
classical guitar intro, dark piano, 808 drums, moody synth bass, 
strings, electric guitar, sad song, tragic, melancholic, soulful singing
```

**格式二：分行关键词组（Style / Instrument / Vocal）**
```
Style: chicago rap, introspective, melancholic
Instrument: Dark piano, 808 drums, moody synth bass, strings, electric guitar
Vocal: Male tenor, raw emotional delivery, whispered rap in verses
```

规则：
- **乐器必须写**（piano / acoustic guitar / electric guitar / 808 drums / strings 等）
- 全部英文逗号分隔关键词
- 流派词：Chinese indie folk, chicago rap, emo pop, folk rock 等
- 人声音色：male baritone, raw emotional, whispered rap, soulful singing 等
- 情绪词：melancholic, bittersweet, tragic, nostalgic, introspective 等
- 不需要 [Verse] / [Hook] 等结构标注
- 字符限制：≤ 1000 字符

### 3.2 段落描述规范

**人声音色**：
- 安静/亲密：raw, whispered, breathy, intimate, late-night
- 爆发/情绪：powerful, anthemic, belting, emotional grit
- 叙事/口语：conversational, intimate, natural
- 蓄力：building intensity, layered vocals

**情绪标签**：
- melancholic（忧郁）、reflective（沉思）、nostalgic（怀旧）
- hopeful（希望）、resigned but not defeated（认命但不认输）
- bittersweet（苦乐参半）、sincere（真诚）

**制作标签**：
- soft-to-loud / dynamic contrast（动态对比）
- intimate bedroom production（私密卧室感）
- emotional build（情绪递进）
- half-time feel（半速副歌）

### 3.3 风格词汇参考

| 流派 | Style 关键词 |
|------|------------|
| Chinese indie folk | acoustic guitar, fingerpicking, intimate, storytelling |
| Chinese folk rock | electric guitar, distorted, driving drums, anthemic |
| Chinese pop ballad | piano, layered synth, modern pop production |
| Chinese indie rock | electric guitars, drums, introspective |
| 英文摇滚 | hard rock, driving, powerful, belting |

### 3.4 字符限制
- **V5_5 ≤ 1000 字符**（超限会被截断）
- 实测安全线：≤ 850 字符
- 检查命令：`python3 -c "s=open('style.txt').read(); print(len(s))"`

---

## 四、第三步：生成纯音乐（instrumental）

### 4.1 目的
- 用风格提示词先生成纯音乐，确认音乐风格
- instrumental=True 只生成伴奏，不生成人声
- Suno 返回的 `tags` 字段包含它实际用的风格描述，可锚定后续人声版

### 4.2 命令

```bash
cd /Users/mima0000/Documents/suno\ 自动化

python3 scripts/generate_instrumental.py \
  --title "歌曲名" \
  --style "Chinese indie folk rock, melancholic, introspective, storytelling, bittersweet, nostalgic... (完整风格描述)" \
  --out "output/歌曲名/source/instrumental.mp3"
```

### 4.3 instrumental 生成成功后
- 下载纯音乐到 `source/instrumental.mp3`
- 记录 Suno 返回的 `tags`（含完整风格描述）
- 听纯音乐，确认风格方向

### 4.4 instrumental_task_record.json
生成后自动保存，字段说明：
```json
{
  "song": "歌曲名",
  "instrumental": true,
  "task_id": "Suno任务ID",
  "style_input": "提交时的style描述",
  "style_tags_from_suno": "Suno实际用的tags（后续锚定用）",
  "final_response": { ... }
}
```

---

## 四、第三步：生成完整歌曲

### 5.1 准备文件

**source/lyrics.txt**：
```
歌词全文（带结构标签）
```

**source/style_prompt.txt**：
```
[Hook]
[Verse 1] raw male vocal, whispered, late-night, guitar fingerpicking
[Pre-Chorus] building intensity, melancholic undertone
[Hook] powerful male vocal, anthemic, emotional
...

Chinese indie folk rock, melancholic, introspective, storytelling, bittersweet, nostalgic, reflective, resigned but hopeful, late-night solitude, male baritone, raw emotional vocal, confessational, conversational, piano, acoustic guitar, emotional build, dynamic contrast, soft-to-loud arrangement
```

**source/brief.txt**：
```
# 《歌曲名》歌曲 Brief

## 主题
一句话描述

## 情绪弧线
情绪变化路径

## 风格定位
风格描述

## 人声
音色描述
```

### 5.2 命令

```bash
python3 scripts/generate_song.py --song 歌曲名 \
  --lyrics output/歌曲名/source/lyrics.txt \
  --style output/歌曲名/source/style_prompt.txt
```

### 5.3 脚本自动做的事
1. 提交 Suno 生成任务
2. 轮询等待 SUCCESS
3. 下载 v1.mp3 + v2.mp3
4. 保存 task_record.json
5. 整理 upload/ 目录（歌曲名_v1.wav / v2.wav / lyrics.txt / cover_1440.png）
6. 预留 source/audio_pre_master.wav（母带前快照）

### 5.4 母带（脚本自动失败时手动）

```bash
ffmpeg -y -i source/audio_pre_master.wav \
  -ar 44100 -ac 2 -sample_fmt s16 \
  -af "loudnorm=I=-14:TP=-0.5:LRA=11" \
  upload/歌曲名_v1.wav
```

---

## 五、第四步：验收

### 6.1 命令

```bash
python3 scripts/verify_delivery.py output/歌曲名
```

### 6.2 番茄平台硬要求

| 项目 | 要求 |
|------|------|
| 音频格式 | WAV，≥44.1kHz，≥16bit，双声道；必须交付 v1.wav + v2.wav |
| 歌词 | TXT，≤1MB，UTF-8，按断句换行，无结构/时间轴标签 |
| 封面 | JPG/JPEG/PNG，≥1440×1440，≤10MB |
| 歌曲名 | 必填 |

### 6.3 母带标准（Spotify）
- 响度：-14 LUFS ± 2
- 峰值：≤ -0.5 dBTP
- 动态：LRA 5-15（偏小声乐风格可接受 WARN）

### 6.4 合格标准
- **FAIL: 0**（任何 FAIL 不可上传）
- WARN 不阻断（可接受）

---

## 六、第五步：交付目录结构

```
output/歌曲名/
├── README.md                  # 项目说明
├── CHECKLIST.md              # 验收清单
├── submission.md              # 上传播放记录
├── brief.txt                 # 创作简报
├── lyrics.txt                # 歌词
├── style_prompt.txt          # 风格提示词
├── 歌曲名_v1.mp3            # 初版音频（mp3）
├── 歌曲名_v1.wav            # 初版音频（WAV）
├── 歌曲名_v2.mp3            # 修订版音频（mp3）
├── 歌曲名_v2.wav            # 修订版音频（WAV）
├── source/
│   ├── brief.txt
│   ├── lyrics.txt
│   ├── style_prompt.txt
│   ├── instrumental.mp3      # 纯音乐
│   ├── instrumental_task_record.json
│   ├── task_record.json      # 人声版KIE记录
│   ├── cover_v1.png / cover_v2.png
│   └── audio_pre_master.wav  # 母带前快照
└── upload/
    ├── 歌曲名_v1.wav       # 母带后主版
│   ├── 歌曲名_v2.wav       # 母带后备版
    ├── lyrics.txt           # 剥标签歌词
    ├── cover_1440.png       # 封面
    └── submission.md         # 上传信息
```

---

## 八、常见问题

### Q1：脚本自动母带失败怎么办？
```bash
# 手动执行
ffmpeg -y -i source/audio_pre_master.wav \
  -ar 44100 -ac 2 -sample_fmt s16 \
  -af "loudnorm=I=-14:TP=-0.5:LRA=11" \
  upload/歌曲名_v1.wav
```

### Q2：Suno 中文咬字不准怎么办？
- 用 v4 模型 Remaster
- 同音字代替
- 拼音代替
- Song Editor 编辑

### Q3：音频时长太短（<120s）？
- 检查歌词是否太短（Suno 生成时长与歌词量相关）
- 歌词至少 40-50 行
- 补充 Verse / Pre-Chorus 段落

### Q4：风格偏离预期？
- 重新生成（AI 有随机性）
- 调整 Style Prompt 关键词
- 参考 Suno 返回的 tags 调整

### Q5：沙盒封网络下载失败？
- 换 CDN 地址：`https://cdn1.suno.ai/{clip_id}.mp3`
- 用本地 Mac 终端运行脚本

---

## 九、关键参数速查

| 参数 | 值 |
|------|------|
| 模型 | V5_5（禁用 V4）|
| instrumental | True（纯音乐）/ False（人声）|
| Style Prompt 上限 | ≤ 1000 字符 |
| 轮询间隔 | 15秒 |
| 轮询超时 | 600秒 |
| 母带响度 | -14 LUFS |
| 母带峰值 | -0.5 dBTP |
| 封面分辨率 | ≥ 1440×1440 |
| 歌词格式 | TXT，UTF-8，无标签 |
