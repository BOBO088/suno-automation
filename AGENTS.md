# AGENTS.md - Suno AI 音乐制作项目入口

> **所有 AI Agent 进入本项目的第一入口。**
> 请先完整阅读本文档，再引用 `llm-wiki/` 目录中的知识库。

---

## 项目简介

使用 Suno AI 制作原创歌曲（歌词创作 → 编曲 → 标签配置 → 生成 → 整理交付），目标平台为抖音 + B 站 + 番茄 + QQ 音乐。

**核心工具**：
- [Suno](https://suno.com) — AI 音乐生成平台
- [番茄音频创作平台](https://www.novelfm.com/creator/music/home) — 上传播放平台
- [QQ 音乐](https://y.qq.com) — 腾讯旗下音乐平台（首次上传待验证具体硬要求）

**目标平台**：抖音 + B 站 + 番茄 + QQ 音乐（4 平台多发，非独家）

---

## Agent 完整工作流程

### 第一步：读取知识库
进入项目后，**必须**按以下顺序阅读：

1. `AGENTS.md`（本文件）
2. `llm-wiki/README.md` — 知识库总览
3. `llm-wiki/合并流派速查.md` — 16 流派合并表（9 核心 + 7 扩展，2026-06-28 终极融合版）
4. `llm-wiki/模板/歌词创作模板.md` — 歌词创作方法
5. `llm-wiki/suno/风格提示词模板库.md` — Suno 提示词模板
6. `llm-wiki/suno/特殊歌曲生成指南.md` — 特殊类型歌曲生成方法
7. `llm-wiki/suno/KIE_API调用指南.md` — Suno API 调用（生成/轮询/时间轴歌词）
8. `llm-wiki/suno/实测反馈与调优.md` — 项目内 8 首歌的 BPM/调式实测数据 + style_prompt 调优建议
9. `llm-wiki/suno/反向画像_用户风格指纹.md` — 用户风格指纹聚类（主轴线/次轴线/暗线）
10. `llm-wiki/suno/A_B实验方法.md` — A/B 风格实验工作流
11. `llm-wiki/行业趋势/当代华语国风歌曲趋势.md` — 流行趋势参考

### 第二步：了解创作需求
- 歌曲主题方向（由用户指定，或根据趋势提议）
- 目标风格（江湖豪情/婉转叙事/洒脱通透/温柔缱绻）
- 人声音色偏好（男声/女声/对唱）
- 目标平台（抖音 + B 站 + 番茄 + QQ 音乐）

### 第三步：歌词创作
**参考文档**：**`llm-wiki/作词体系/我的作词方法_v3.md`（终极融合版 · 9 大流派 / 13 步流程 / 16 公式 / 20 项自检 · 全部方法论的入口）** + `llm-wiki/作词体系/方文山歌词创作体系.md` + `llm-wiki/作词体系/瑞业金职业作词体系.md`

1. 确定歌词风格类型
2. 写主歌（叙事铺陈，建立场景，4-8句）
3. 写副歌（情感爆发，含记忆钩子 Hook，4-8句）
4. 写桥段（提供对比和转折，2-4句）
5. 检查韵脚节奏（瑞业金体系：快歌密韵/慢歌疏韵）
6. 设计气口（在需要换气处加逗号，拖长音用 ~）

### 第四步：Suno Style Prompt 配置
**参考文档**：**`llm-wiki/suno/我的Suno提示词方法_v2.md`（终极融合版 · 9 大流派模板 / 6 高级技巧 / 5 陷阱 / V5 ≤1000 字符 · 全部提示词方法的入口）** + `llm-wiki/suno/风格提示词模板库.md`

1. 选择对应风格的 Style Prompt 模板
2. 根据歌词内容调整：
   - 人声音色（male/female + 类型）
   - 乐器配置（古筝/二胡/钢琴等）
   - 情绪标签（melancholic/epic/romantic等）
3. 在模板中加入歌词结构标签：`[Verse]` / `[Chorus]` / `[Bridge]` / `[End]`

### 第五步：Suno 生成与迭代
**参考文档**：`llm-wiki/suno/Suno操作指南.md` + `llm-wiki/suno/特殊歌曲生成指南.md`

1. 在 Suno 粘贴 Style Prompt + 歌词
2. 选择 v4 模型（中文咬字更好）
3. 点击 Create 生成
4. 检查结果：
   - 咬字正确？→ 用 v4 或 Remaster 修正
   - 风格符合？→ 调整 Style Prompt
   - 情绪到位？→ 调整歌词或添加情绪标签
5. 如需修改，参考「中文咬字修正五种方法」：
   - 同音字代替 / 拼音代替 / Cover Song / Song Editor / Replace Section

> **API 调用上下文**：生成/轮询/下载/时间轴歌词/状态机的权威 spec 已沉淀到 `llm-wiki/suno/KIE_API调用指南.md`，可复用脚本见 `scripts/generate_song.py`。模型选 V5_5，禁用 V4（style 限 200 字符会被砍）。

### 第五步（变体）：分步生成（instrumental → 人声）
**适用场景**：你想先确定音乐风格，再填词生成人声版。比"写 prompt → 直接生成"更可控。
**参考文档**：`llm-wiki/suno/分步生成工作流_instrumental人声.md`

**三步走**：
1. **批量生成纯音乐变体**（`instrumental=True`，2-3 个）：
   ```bash
   python3 scripts/generate_instrumental.py \
     --title "歌曲名_A" \
     --style "Chinese pop ballad, piano-led, emotional, 80 BPM" \
     --out output/歌曲名/source/instrumental_A.mp3
   # 变体 B/C 同理，换 --style
   ```
2. **你听，选一个**：挑最喜欢的纯音乐变体
3. **用选中的 style 生成人声版**（从 `task_record_*.json` 读 `tags` 字段锚定）：
   ```bash
   python3 scripts/generate_song.py --song 歌曲名 \
     --lyrics output/歌曲名/source/lyrics.txt \
     --style output/歌曲名/source/style_from_instrumental.txt
   ```

**注意**：两次生成独立，时长可能差几秒；tags 里的 vocal 描述不一定准确，人声版需补写 `Vocals:` 行。

> **脚本**：`scripts/generate_instrumental.py`（纯音乐专用，支持 --task-id 补救模式）。

### 第六步 a：交付标准（番茄音乐创作中心 — 权威）

**这一节是上传的硬要求源头**，所有 Agent 整理 `upload/` 目录时必须按这个标准核查。
原始资料来源：番茄音频创作中心（https://www.novelfm.com/creator/music/home）上传页面。
**页面未明确说明**的地方已逐项标注。

#### A. 必须上传的文件

| # | 字段 | 格式要求 | 页面未明确说明 |
|---|------|----------|----------------|
| 1 | **音频** | WAV 或 MP3；采样率 ≥ 44.1 kHz；采样位深度 ≥ 16 bit；双声道。脚本默认 wav（KIE 只返 mp3，本地 ffmpeg 转 16bit/44100Hz/立体声）；传 `--audio-format mp3` 保持 mp3 | — |
| 2 | **歌词** | TXT；文件 ≤ 1 MB；内容与音频完整匹配；按断句换行 | — |
| 3 | **封面** | JPG / JPEG / PNG；分辨率 ≥ 1550×1550（宽×高均≥1550）；文件 ≤ 10 MB | — |
| 4 | **歌曲名称** | 必填表单字段 | 字数限制、字符集、是否允许重复（页面未明确说明） |

#### B. 不允许的歌词文件形式（页面未列，由平台通用规则反推）

- ❌ LRC / KRC 等带时间轴的格式（番茄只吃纯 TXT）
- ❌ 含 `[Verse]` `[Chorus]` `[00:15:30]` 等结构/时间标签
- ❌ 编码非 UTF-8 导致乱码

#### C. 自动验收清单

每首歌交付前跑 `scripts/verify_delivery.py <song_dir>`（或人工照 `llm-wiki/模板/交付检查清单.md` 逐项勾），任何一项不通过都不可上传。

---

### 第六步 b：4 平台分发与认证（2026-06-28 新增）

> **来源**：扶摇 SUNO 教程 V2 平台认证章节 + 多平台决策（用户拍板：多发，不独家）

#### A. 4 平台分发策略

| 平台 | 角色 | 交付包 |
|------|------|--------|
| **番茄音频创作中心** | 主上传（novelfm.com 标准交付）| audio.wav + lyrics.txt + 图片.png（1550×1550） |
| **QQ 音乐** | 副上传（首次待验证） | 同番茄包（wav+txt+png，假设兼容）|
| **抖音** | 视频分发 | 9:16 竖屏视频（cover 压暗 + 滚动歌词）|
| **B 站** | 视频分发 | 16:9 横屏视频（同上）|

> **首次上传 QQ 音乐时务必记录平台硬要求**（音频/歌词/封面/时长/字符集），验证后补回本节。

#### B. 平台通用硬要求（3 条强 + 1 条弱）

| # | 要求 | 强度 | 来源 |
|---|------|------|------|
| 1 | **AI 独家原创** — 不能搬运、翻唱、拼接改写 | 强 | 扶摇教程 / 通用版权 |
| 2 | **必须有人声** — 纯音乐/伴奏不算 | 强 | 扶摇教程 / 各平台 |
| 3 | **时长 ≥ 90 秒** — 番茄标准，QQ 音乐 / 抖音 / B 站通用 | 强 | 番茄硬要求 |
| 4 | **AI 作品标记** — 上传时勾选"AI 生成" | 弱 | 扶摇教程（影响推荐，自决）|

#### C. 不要求独家（与扶摇教程差异）

- 扶摇教程建议"不能同步发其他平台"以保独家认证
- **本项目 4 平台多发**，独家 OUT
- 影响：金曲奖/创作奖等独家认证类奖项可能不适用；传播分成正常
- **奖项两条线**（扶摇 §十三.6）：金曲奖靠**传播量**（多平台分发有利）/ 创作奖靠**完成度**（不依赖独家）— 多平台不影响创作奖

#### D. 平台变现思路

- **网易云音乐 / 番茄**：上传获取播放分成（依赖歌名/封面吸引点击）
- **QQ 音乐**：独家首发更有分成优势
- **抖音 / 快手**：背景音乐 ID 绑定，追踪使用来源
- **YouTube**：音乐频道广告分成（适合 7 扩展英文流派）
- **番茄音乐创作中心**：通过"创作者激励"分发到网易云主站

---

### 第七步：上传发布（4 平台）
- 抖音：前3秒吸引力，封面文字醒目，标题含关键词
- B站：标题有话题感，配合视频内容

> 歌曲名是否需要避开"最/第一/全网首发"等绝对化用词由上传者自审；本节属于发布运营，不是平台硬要求。

### 第七步 b：歌词视频自动产出（抖音 / B站 / 番茄 / QQ 音乐）

交付完 `<歌名>_v1.wav` + `lyrics.txt` + `upload/图片.png` 后，如果用户要做配套视频，**用 ffmpeg + PIL 自拼**（cover 压暗 + 滚动歌词帧 + ffmpeg H.264/AAC 合成），不要引用已不存在的 `skills/lyric-video-generator/`。

**两种用途**（以 `图片.png` 为输入，不再用 `cover_1440.png`）：
- **抖音（9:16 竖屏）**：`ffmpeg -loop 1 -i upload/图片.png -i <歌名>_v1.wav -vf "scale=1080:1920,..." -aspect 9:16 -shortest out_douyin.mp4`
- **B站（16:9 横屏）**：同上加 `-vf scale=1920:1080 -aspect 16:9`

**自拼关键点**：
- PIL 渲染滚动歌词帧（cover 背景模糊压暗 + 当前行高亮 + 上下两行上下文），2 fps 出图
- ffmpeg 把帧 -r 30 补帧 + 音视频合成 H.264/AAC/yuv420p/faststart
- 单条视频 ≈ 10 MB/分钟；自动剥离 `[Verse]/[Chorus]` 等结构标签
- 假设歌词均匀分布；不做 LRC 时间轴精确同步（输入不接受时间轴）

**依赖**：ffmpeg / ffprobe / PIL 全在 PATH 或预装；中文走系统 PingFang/Hiragino/Songti。

**为什么不放第七步 a**：番茄音乐创作中心**只吃音频+歌词+封面**，视频不在硬要求里；这是发布阶段的增值产物。

### 第七步 c：A/B 风格实验

当你**不确定一个主题该走哪个风格**时，跑 A/B 实验。共享同一份歌词、对比两份（或多份）style_prompt 的产出。

**入口**：`scripts/run_ab_test.py`
**报告**：`scripts/build_experiment_report.py`
**示范**：`output/A_B_demo/`（凌晨三点的城市 — rock vs 国风）

**典型场景**：
- 用户在主轴线（rock）和次轴线（国风）之间犹豫
- 想验证新想法（"加一段英文说唱行不行"）vs 基线
- 想跑同一首歌的中文版 vs 英文版

**使用流程**：

1. 准备目录 `output/<song>/source/`：放 `brief.txt` + `lyrics.txt` + 多个 `style_*.txt`
2. 跑：`python3 scripts/run_ab_test.py --song <song> --variants "v1=style_rock.txt,v2=style_xiqu.txt"`
   - 每个 variant 独立 KIE 提交（task_id 不同）
   - 产出归档到 `output/<song>/variants/<variant>/source/` + `upload/`
3. 听完后填 `output/<song>/variants/variants_ranking.json` 的 rank/score/notes
4. 跑：`python3 scripts/build_experiment_report.py --song <song>`
   - 自动测 BPM/调式（复用 `chord-bpm-key-analyzer` skill）
   - 生成 `variants/experiment_report.md` 含排名 + 实测数据 + Style Prompt 对比
5. 把胜出者的 style_prompt 沉淀到 `llm-wiki/suno/风格提示词模板库.md`
6. （可选）把胜出者的 source 复制到 `output/<song>/source/`，决定主线交付

**约束**：
- 至少 2 个 variant（否则就退化成普通生成）
- 每个 variant 的 style_prompt 必须有显著差异（genre/instrument/vocal 至少改一项）
- 单次生成 60-180s，N 个变体串行 ≈ N × 2-3 分钟
- 沙盒封了网络 → `run_ab_test.py` 在沙盒内会失败，需在本地跑

**为什么放第七步 c**：A/B 实验是「先试再定」的工作流，适合"还在探索方向"时；普通生成（`generate_song.py`）是"已定方向，只差交付"。


---

## 知识库结构（llm-wiki）

```
llm-wiki/
├── README.md                          # 知识库总览
├── suno/
│   ├── 标签体系总览.md                 # 流派+情绪+乐器+结构全标签
│   ├── 人声音色提示词.md               # 6大类人声音色提示词
│   ├── 音乐术语中英文对照表.md         # 音乐术语中英对照（供Suno提示词用）
│   ├── 元标签参考表.md                 # 元标签（含中文翻译和解释）
│   ├── Suno操作指南.md                # 基础操作+v3/v4差异+Remaster
│   ├── KIE_API调用指南.md             # API调用端点+响应结构+轮询+时间轴歌词
│   ├── 我的Suno提示词方法_v2.md        # 终极融合版 · Suno操作+高级提示词+模板库+特殊歌曲（9 大流派 / 6 高级技巧 / 5 陷阱 / V5 ≤1000 字符）
│   ├── 风格提示词模板库.md             # 各风格完整Style Prompt模板
│   ├── 特殊歌曲生成指南.md             # 对唱/戏曲/粤语/气口/英文摇滚/古风/phonk
│   └── 实测反馈与调优.md               # 项目内真实 BPM/调式数据 + style_prompt 调优
├── 作词体系/
│   ├── 我的作词方法_v3.md             # 终极融合版 · 黄家驹+方文山+瑞业金+等什么君+2015-2025 五流派（9 大流派 / 13 步流程 / 16 公式 / 20 项自检）
│   ├── 我的作词方法_v2.md             # v2 升级版（保留作流程演进参考）
│   ├── 我的作词方法_v1.md             # v1 初版（保留作历史参考）
│   ├── 2015-2025_热歌作词方法.md       # 当代热歌技法（抖音钩子/白描/民谣/古风/戏腔五流派）
│   ├── 方文山歌词创作体系.md           # 方文山26讲（意象/韵脚/修辞/歌名）
│   └── 瑞业金职业作词体系.md           # 瑞业金25讲（四声匹配/快慢歌/家具概念）
├── 行业趋势/
│   └── 当代华语国风歌曲趋势.md         # 2020-2025年国风热歌完整分析
├── 参考资料/
│   ├── 黄家驹作词风格.md              # Beyond宏大叙事/留白/情绪递进
│   └── 等什么君歌曲风格.md            # 5大风格分类+歌词技法
└── 模板/
    ├── 歌词创作模板.md               # 主歌/副歌/桥段填空模板+气口设计
    ├── 风格提示词模板.md             # Suno Style Prompt 组合模板（直接拷贝用）
    └── 交付检查清单.md               # 番茄平台上传验收清单
```

---

---

## 产出目录（output）

> **交付铁律（2026-07-10 用户拍板）**：新歌只产 5 文件类型—— `<歌名>_v1.wav` / `<歌名>_v2.wav` / `lyrics.txt` / `submission.md` / `upload/图片.png`（1550×1550）。其余（mp3 / cover_1440.png / README / CHECKLIST / 根 submission / cover_v*.jpeg 等）一律不生成。`source/` 内部审计保留但**不交付**。

每首歌曲一个独立项目文件夹，结构如下：

```
output/
└── <歌曲名称>/
    ├── <歌曲名>_v1.wav                # 初版音频（v1 主用，番茄上传）
    ├── <歌曲名>_v2.wav                # 修订版音频（v2 备选）
    ├── lyrics.txt                     # 纯歌词（无结构标签，番茄上传）
    ├── submission.md                  # 上传表单填写信息
    ├── upload/
    │   └── 图片.png                   # 封面（1550×1550 PNG，番茄上传）
    └── source/                        # 内部审计（不在交付范围）
        ├── brief.txt                  # 创作简报（主题/风格/目标平台）
        ├── lyrics.txt                 # 含结构标签的原始歌词
        ├── style_prompt.txt           # 最终 Style Prompt
        ├── task_record.json           # Suno KIE 任务记录
        ├── cover_v1.png               # Suno 原始封面（多 variant）
        ├── cover_v2.png
        └── <歌曲名>_v{1,2}_pre_master.wav  # 母带前快照


---

## 参考学习资料

| 来源 | 内容 |
|------|------|
| U盘 AI音乐/方文山/ | 26讲PDF笔记（方文山歌词创作教程） |
| U盘 AI音乐/瑞业金/ | 25讲PDF笔记（瑞业金职业作词教程） |
| U盘 AI音乐/suno教程/ | 30+讲PDF笔记（Suno操作教程，含对唱/戏曲/粤语/咬字修正等） |
| U盘 AI音乐/Suno*.txt | Suno标签提示词技术文件 |
| U盘 AI音乐/元标签.xlsx | Suno元标签参考表 |
| 对话学习 | 方文山、瑞业金、黄家驹、等什么君风格整理 |
| 番茄音频创作中心 | 交付标准（手动查看） |

---

## 注意事项

1. **中文咬字**：生成后检查咬字，用 v4 或 Remaster 修正；参考「咬字修正五种方法」
2. **韵脚节奏**：歌词韵脚是关键，不可忽视（快歌密韵，慢歌疏韵）
3. **Style Prompt 优先**：先写好提示词再生成，不要依赖AI自动判断风格
4. **戏腔歌词格式**：必须用文言文，不能用现代白话
5. **粤语注意**：可用AI转换，但需人工检查地道性
6. **多次生成**：AI有随机性，男女对唱成功率约40-60%，需耐心"抽卡"
7. **Funk/蒸汽波**：需用V3版本生成，再用V Master优化音质
8. **交付前核查**：上传前务必按 `llm-wiki/模板/交付检查清单.md` 逐项核查

9. **默认交付模式（2026-07-10 改为 5 文件）**：凡是用户说「生成一首歌 / 做首歌 / 出一首 / 跑一首」，直接跑 `python3 scripts/generate_song.py --song <歌名>`，**不要中途停下问要不要整理**。交付 = `<歌名>_v1.wav` + `<歌名>_v2.wav` + `lyrics.txt` + `submission.md` + `upload/图片.png`（1550×1550）。跑完 `scripts/verify_delivery.py <歌_dir>` 且 `OK ≥ FAIL` 才算交付完成。`source/` 内部审计保留但**不在交付范围**。例外：用户显式说「只写歌词」/「只生成音频」/「先别整理」/「我要完整交付（含 README/CHECKLIST）」，按用户说的来。
10a. **`source/audio_pre_master` 扩展名演进**：早期（不屈、会说话的眼睛_rock 2 首）母带前快照为 `.mp3`，自「你的眼睛_v2」起统一改为 `.wav`（保留 16bit/44.1kHz/立体声原始信号）。两种格式都满足母带处理需要；如要统一成 `.wav` 可用 `ffmpeg -i source/audio_pre_master.mp3 -ar 44100 -ac 2 -sample_fmt s16 source/audio_pre_master.wav`。

10. **母带级交付标准**：所有上传 `upload/audio.wav` 必须经过 ffmpeg 母带（Spotify 标准 -14 LUFS / TP ≤ -0.5 / LRA 5-15）。`scripts/generate_song.py` 默认自动跑母带（`master_audio()` 在 wav 转码后调用），可用 `--no-master` 跳过（仅用于排错或对照测试）；母带前快照保留到 `source/audio_pre_master.wav` / `source/audio_pre_master.mp3`。`scripts/verify_delivery.py` 已加 3 项母带检测（响度/峰值/动态），超区间走 WARN 不阻断。**音频文件大小 50MB 是脚本软建议（页面未明确说明），母带 wav 偏大可接受。** 详细流程与命令见 `llm-wiki/suno/后期母带处理.md`。
