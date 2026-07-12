# 我的 Suno 提示词方法 v2（终极融合版 · 2026-06-19）

> **融合源**：Suno 操作指南 + 高级提示词技巧 + 风格提示词模板库 + 特殊歌曲生成指南 + 人声音色提示词 + 元标签参考表 + 标签体系总览 = **9 大流派模板 / 6 高级技巧 / 5 陷阱 / 1000 字符限制**
> **目标**：让 Suno 生成效果达 80% 流行歌水准

---

## 一、Suno V5 硬限制（必须知道）

| 限制 | 值 | 来源 |
|------|----|------|
| 风格 prompt ≤ | **1000 字符** | V5_5 API 422 验证 |
| 章节标签 | [Verse]/[Pre-Chorus]/[Hook]/[Bridge]/[Outro] | Suno 协议 |
| 时间标签 | 不支持（V5 自动决定时长） | 观察 |
| 单次生成时长 | 4-5 分钟（不可控） | 5 首歌实测 |

---

## 二、9 大流派 Suno 模板（实战可用）

### 模板 1：都市摇滚（Beyond 风）

```text
[Hook]
[Verse 1] raw male vocal, whispered, late-night tone, humming
[Pre-Chorus] urgent male vocal, building intensity, hushed whisper
[Hook] powerful male vocal, anthemic soaring, full band, half-time feel
[Verse 2] raw male vocal, whispered, more desperate
[Pre-Chorus] urgent, building intensity
[Hook] powerful male vocal, anthemic soaring
[Instrumental Solo] electric guitar solo with erhu, no vocals
[Bridge] reflective, intimate male vocal, ad-libs
[Final Hook] powerful male vocal, full band, climactic
[Outro] fading, whispered

Style: Hong Kong 90s Cantopop rock, Beyond-influenced, anthemic ballad, polished
Mood: rebellious, defiant, hopeful, urban loneliness, cinematic
Vocals: male baritone, raw raspy, emotional grit, powerful belting, Cantonese rock timbre
Tempo: 75-90 BPM, half-time chorus
Special: piano intro, distorted electric guitars, lush strings, heavy drums, erhu accents, dynamic contrast, soft vocal ad-libs and humming
```

### 模板 2：抖音钩子派（3 秒抓人）

```text
[Hook]
[Verse 1] tight male vocal, conversational, mid-tempo
[Pre-Chorus] building intensity, layered vocals
[Hook] soaring vocal, anthemic, full band
[Verse 2] tight male vocal, conversational
[Pre-Chorus] building intensity
[Hook] soaring vocal, anthemic
[Bridge] stripped back, intimate vocal, building
[Final Hook] soaring vocal, climactic, with new line
[Outro] fading

Style: Chinese pop, modern pop ballad, hook-driven, TikTok-friendly, anthemic
Mood: emotional, nostalgic, hopeful, bittersweet, vulnerable
Vocals: male tenor, clean, warm, conversational with belting
Tempo: 80-95 BPM, driving
Special: piano, light drums, layered synth pads, modern pop production, simple structure
```

### 模板 3：白描叙事派（毛不易式）

```text
[Verse 1] soft male vocal, conversational, intimate
[Verse 2] soft male vocal, building slightly
[Hook] emotional male vocal, restrained, heartfelt
[Verse 3] soft male vocal, reflective
[Hook] emotional male vocal, building
[Outro] fading

Style: Chinese indie folk, singer-songwriter, intimate, conversational
Mood: reflective, melancholic, warm, nostalgic, authentic
Vocals: male baritone, soft, natural, conversational, slight rasp
Tempo: 70-80 BPM, mid-tempo
Special: acoustic guitar, light piano, minimal percussion, intimate production
```

### 模板 4：民谣故事派（赵雷式）

```text
[Intro] acoustic guitar fingerpicking
[Verse 1] warm male vocal, storytelling
[Verse 2] warm male vocal, narrative, building
[Hook] anthemic male vocal, emotional release
[Verse 3] warm male vocal, reflective
[Hook] anthemic male vocal, climactic
[Outro] fading, acoustic guitar

Style: Chinese folk, indie folk, singer-songwriter, narrative
Mood: nostalgic, melancholic, warm, storytelling, intimate
Vocals: male baritone, warm, slightly raspy, storytelling delivery
Tempo: 75-85 BPM, mid-tempo
Special: acoustic guitar strumming, light percussion, harmonica, folk production
```

### 模板 5：戏谑自嘲派（薛之谦式）

```text
[Hook]
[Verse 1] conversational male vocal, soft, intimate, late-night
[Pre-Chorus] building intensity, ironic undertone
[Hook] conversational male vocal, ironic to sincere shift, half-time feel
[Verse 2] conversational male vocal, more vulnerable
[Pre-Chorus] building intensity
[Hook] conversational male vocal, ironic to sincere
[Bridge] reflective, intimate, soft vocal ad-libs
[Final Hook] conversational male vocal, climactic, with new line
[Outro] fading, whispered

Style: Chinese pop, modern pop ballad, hook-driven, ironic, self-deprecating
Mood: bittersweet, ironic, vulnerable, hopeful, self-deprecating
Vocals: male baritone, conversational with belting, ironic delivery
Tempo: 80-95 BPM, half-time feel
Special: piano intro, acoustic guitar, light drums, layered synths, modern pop production
```

### 模板 6：流行情歌派（陈奕迅/林俊杰）

```text
[Intro] soft piano, strings
[Verse 1] male tenor, clean warm, intimate
[Pre-Chorus] building intensity, emotional
[Hook] male tenor, soaring, belting, emotional climax
[Verse 2] male tenor, building
[Pre-Chorus] building intensity
[Hook] male tenor, soaring
[Bridge] reflective, intimate, soft vocal ad-libs
[Final Hook] male tenor, climactic, with new line
[Outro] fading

Style: Chinese pop ballad, melodic, emotional, timeless
Mood: romantic, melancholic, hopeful, nostalgic, vulnerable
Vocals: male tenor, clean warm, emotional, with powerful belting
Tempo: 70-85 BPM, mid-tempo ballad
Special: piano, strings, soft drums, layered synths, polished production
```

### 模板 7：古风国潮派（方文山式）

```text
[Intro] guzheng, bamboo flute
[Verse 1] traditional male vocal, melancholic, classical Chinese folk
[Hook] emotional male vocal, soaring, Chinese traditional music
[Verse 2] traditional male vocal, building
[Hook] emotional male vocal, soaring
[Bridge] reflective, guzheng and erhu duet
[Final Hook] emotional male vocal, climactic
[Outro] fading, guzheng

Style: Chinese ancient style, Chinese traditional music, folk ballad, cinematic
Mood: nostalgic, melancholic, elegant, ancient atmosphere
Vocals: male baritone, traditional Chinese folk tone, slight vibrato
Tempo: 60-80 BPM, slow, downtempo
Special: guzheng, erhu, bamboo flute, soft strings, no heavy drums
```

### 模板 8：戏曲戏腔派（等什么君式）

```text
[Intro] classical Chinese opera instruments
[Verse] classical Chinese opera vocal, [Falsetto], Chinese traditional
[Hook] emotional opera crossover vocal, head resonance, soaring
[Verse 2] classical Chinese opera vocal, building
[Hook] emotional opera crossover vocal, climactic
[Bridge] reflective, classical Chinese opera
[Final Hook] emotional opera crossover vocal, full power
[Outro] fading

Style: Chinese traditional music, Peking opera crossover, Chinese folk
Mood: dramatic, emotional, classical Chinese atmosphere
Vocals: opera crossover vocal, falsetto, head resonance
Tempo: 65-80 BPM, slow, dramatic
Special: guqin, pipa, traditional percussion, classical Chinese atmosphere
```

### 模板 9：英文摇滚派（Heavy Rock）

```text
[Verse 1] male rock vocal, powerful
[Pre-Chorus] male vocal, building intensity
[Hook] male vocal with hysterical belting
[Verse 2] male rock vocal, more intense
[Pre-Chorus] building intensity
[Hook] male vocal, hysterical belting
[Bridge] stripped back, building
[Final Hook] male vocal, full power
[Outro] fading

Style: heavy rock, metal, kv.metal, alternative rock
Mood: intense, powerful, aggressive, dark
Vocals: male vocal, madness, hysterical
Tempo: 140-160 BPM, fast, energetic
Special: drums, bass, electro guitar, build up, instrumental solo
```

---

## 三、6 个 Suno 高级技巧

### 技巧 1：Genre Blending（跨流派混合）
- 直接拼流派：`indie pop + trap` / `chinese folk + rock` / `R&B + hip-hop`
- **实战经验**：直接拼流派比单一流派效果更好，能产生"独特感"

### 技巧 2：Reference Artist Transfer（引用艺人）
- 格式：`Style: Chinese pop, [artist: Eason Chan style], emotional, anthemic`
- 安全的：Eason Chan / Jay Chou / JJ Lin / Mayday
- 较安全的：毛不易 / 薛之谦 / 李荣浩 / 周深
- 不一定支持：具体小众独立音乐人

### 技巧 3：Negative Prompts（负向提示词）
- 用 `-` 减号排除：`no autotune, -no electronic, -no heavy metal, -no EDM`
- **V5 偶尔忽略**，但对"避免某风格"有用

### 技巧 4：Section Structure Tags（精确段落控制）
- `[Intro]` / `[Verse 1]` / `[Verse 2]` / `[Pre-Chorus]` / `[Hook]` / `[Final Hook]` / `[Bridge]` / `[Instrumental Solo]` / `[Spoken Word]` / `[Soft Vocal Ad-libs]` / `[Outro]`

### 技巧 5：Vocal Personas（人声角色 — 5 维）
- 性别：male / female / duet / child
- 音域：tenor / baritone / alto / soprano
- 质感：raw raspy / clean warm / breathy / throaty
- 唱法：conversational / belting / whispered / falsetto
- 情绪：emotional / sarcastic / intimate / powerful

**人声风格配对**：
- 黄家驹/摇滚：raw raspy + belting
- 毛不易/民谣：clean warm + conversational
- 薛之谦/流行：conversational + belting
- 王菲/抒情：breathy + intimate
- 戏腔：falsetto + head resonance

### 技巧 6：Production Style 词汇
- `lo-fi` / `polished` / `vintage 80s` / `raw demo` / `modern production`
- **实战经验**：
  - `lo-fi` = 抖音/独立
  - `polished` = 商业级（v3 必加，要 80% 流行水准）
  - `vintage 80s` = 复古 80 年代
  - `raw demo` = 原始 demo 风

---

## 四、5 个常见陷阱（v2 实战发现）

### 陷阱 1：Suno 不按 BPM 期望生成
- 写 70-80 BPM，Suno 生成 130-140 BPM
- **原因**：训练数据里 130-140 BPM 占大多数
- **解决**：
  - 写明 `half-time feel` 或 `slow tempo`
  - 在 Style 里强调 `downtempo, mid-tempo`
  - 接受事实：Suno 偏中速

### 陷阱 2：V5 限 1000 字符
- Style prompt 超过 1000 字符被 422 拒绝
- **解决**：
  - 砍掉重复的结构标签
  - 简化形容词
  - 移除 `the` `a` 等无意义词
  - 保留所有功能词和具体乐器名

### 陷阱 3：副歌时长失控
- 副歌 4 句，Suno 生成长达 2 分钟
- **解决**：副歌 4 句 + 显式 1 句 1 行，句间用换行断开

### 陷阱 4：人声情绪不到位
- 写 `emotional vocal`，Suno 生成平淡
- **解决**：
  - 显式写 `powerful belting, emotional grit`
  - 写明 `with dynamic build` 或 `climactic delivery`

### 陷阱 5：Genre Blending 偶发跑偏
- 写 `indie pop + trap`，Suno 偏走 trap 太多
- **解决**：
  - 主要流派**写在前面**
  - 次要流派**写得更简短**
  - 接受 20-30% 跑偏

---

## 五、5 维度必填清单（80% 流行歌水准公式）

```text
[章节标签完整]
[结构合理：8-10 个段]
[风格：流派1+流派2 blend]    ← 必填
[情绪：3-4 个词]              ← 必填
[人声：5 维齐全]              ← 必填
[速度：BPM 范围]              ← 必填
[乐器：3-5 个具体乐器]        ← 必填
```

---

## 六、80% 流行歌 Suno 配方

| 流派 | 流派关键词 | Mood 必含 | Vocal 必含 | Tempo | 必加 Special |
|------|-----------|-----------|------------|-------|--------------|
| 都市摇滚 | `Hong Kong 90s Cantopop rock` | defiant, hopeful | raw raspy, belting | 75-90 | piano intro, distorted guitars, erhu |
| 抖音钩子 | `Chinese pop, hook-driven` | emotional, vulnerable | conversational, belting | 80-95 | light drums, layered synths |
| 白描叙事 | `Chinese indie folk` | reflective, authentic | conversational, slight rasp | 70-80 | acoustic guitar, minimal |
| 民谣故事 | `Chinese folk, narrative` | nostalgic, warm | warm, storytelling | 75-85 | acoustic guitar, harmonica |
| 戏谑自嘲 | `Chinese pop, ironic` | ironic, vulnerable | conversational, ironic | 80-95 | piano, layered synths |
| 流行情歌 | `Chinese pop ballad, timeless` | romantic, hopeful | clean warm, emotional | 70-85 | piano, strings, polished |
| 古风国潮 | `Chinese ancient style, cinematic` | melancholic, elegant | traditional folk tone | 60-80 | guzheng, erhu, bamboo flute |
| 戏曲戏腔 | `Chinese traditional, opera crossover` | dramatic, emotional | falsetto, head resonance | 65-80 | guqin, pipa, traditional |
| 英文摇滚 | `heavy rock, metal, kv.metal` | intense, aggressive | raw male, hysterical | 140-160 | distorted guitars, build up |

---

## 七、v2 自检（每次写完必跑）

- [ ] 23 流派选了 1 个？（2026-06-28 扩到 16，2026-06-30 再扩到 23 = 9 核心 + 7 国际扩展 + 7 中文特殊）
- [ ] 风格 ≤ 1000 字符？
- [ ] 5 维度齐全（流派/Mood/Vocals/Tempo/Special）？
- [ ] 章节标签 8-10 段？
- [ ] 至少 1 个 `[Pre-Chorus]` 标签（除了抖音派）？
- [ ] `[Final Hook]` 加了新内容？
- [ ] 否定词 `-no X`（如需）？
- [ ] 人声 5 维齐全？
- [ ] 流派关键词与流派选择一致？
- [ ] 特殊乐器 ≥ 3 个？

**全过 10 项 → Suno 提示词 80% 达标。**

---

## 八、v2 仍欠缺的 3 件事

诚实记录：

1. **Genre Blending** 实际可能偏走某一边（v2 实战：写了 pop+rock，Suno 偏走 pop 多）
2. **副歌加料**靠 Suno 自动，实际可能跟第一次几乎一样
3. **3 秒钩子的"前 3 秒"是 Suno 生成的前 3 秒**——但 Suno 实际可能先出 Intro 不出 Hook

---

## 九、7 扩展流派 Suno 模板（2026-06-28 扶摇融合版）

> **来源**：扶摇 SUNO 教程 V2 的 10 风格 - 9 核心重叠 = 7 扩展
> **覆盖**：英文流行 Pop / 电子舞曲 EDM / 嘻哈说唱 Hip-Hop / 爵士 Jazz / 蓝调 Blues / 古典管弦 / 治愈氛围
> **中文落地建议**：中文创作优先 9 核心模板；7 扩展适合英文/国际化场景或借鉴 1-2 制作元素
> **总览速查**：[合并流派速查.md](../合并流派速查.md) §二

### 模板 10：英文流行 Pop

```text
[Intro] clean electric guitar
[Verse 1] warm male vocal, conversational, mid-tempo
[Pre-Chorus] building intensity, layered vocals
[Hook] soaring vocal, anthemic, full band
[Verse 2] warm male vocal, narrative, building
[Pre-Chorus] building intensity
[Hook] soaring vocal, emotional release
[Bridge] stripped back, intimate vocal, building
[Final Hook] soaring vocal, climactic, with new line
[Outro] fading

Style: pop, modern pop, hook-driven, radio ready, emotional, anthemic, polished
Mood: emotional, hopeful, vulnerable, romantic, nostalgic
Vocals: male tenor, clean warm, emotional, conversational with belting
Tempo: 100-130 BPM, driving, four-on-the-floor
Special: synth lead, layered synth pads, electric guitar, modern pop production, dynamic build
```

### 模板 11：电子舞曲 EDM

```text
[Intro] supersaw synth pad
[Verse 1] breathy vocal, intimate, building energy
[Pre-Chorus] urgent vocal, building to drop, rising synths
[Hook] powerful vocal, anthemic, full energy drop
[Verse 2] breathy vocal, building
[Pre-Chorus] urgent, building to drop
[Hook] powerful vocal, full drop
[Bridge] stripped back, ethereal vocal, breakdown
[Final Hook] powerful vocal, full energy, with new line
[Outro] fading, supersaw fade

Style: EDM, [house/future bass/trance], festival, euphoric, anthemic, mainroom
Mood: euphoric, energetic, uplifting, anthemic, mysterious
Vocals: female alto or male tenor, breathy with belting, anthemic delivery, layered harmonies
Tempo: 125-150 BPM, four-on-the-floor, build-up to drop
Special: supersaw synth, sidechain bass, 808 kick, build-up with rising synths, dramatic drop
```

### 模板 12：嘻哈说唱 Hip-Hop

```text
[Intro] 808 bass hit
[Verse 1] male rap vocal, conversational, swagger
[Hook] melodic rap with autotune, anthemic, catchy
[Verse 2] male rap vocal, narrative, confident
[Hook] melodic rap, anthemic
[Bridge] stripped back, vocal chops, building
[Final Hook] melodic rap, full energy, with new line
[Outro] fading, 808 fade

Style: hip-hop, [boom bap/trap/drill], [情绪] vibe, modern production, [conscious/street]
Mood: [自信/深沉/叙事/狂野], conscious, storytelling, swagger
Vocals: male baritone, rap vocal, swagger delivery, conscious lyricism, autotune on hooks
Tempo: 70-100 BPM (Trap 140 doubled), boom bap drum pattern, 808 sub bass
Special: 808 bass, crisp hi-hats, vinyl crackle (optional), sample loop, layered vocal chops
```

### 模板 13：爵士 Jazz

```text
[Intro] upright bass walking line
[Verse 1] smooth male vocal, intimate, late-night
[Pre-Chorus] building intensity, vocal improvisation
[Hook] smooth male vocal, sophisticated, jazz harmonies
[Verse 2] smooth male vocal, narrative
[Hook] smooth vocal, with scat ad-libs
[Bridge] piano solo, building
[Final Hook] smooth vocal, climactic, with new line
[Outro] fading, brushes on drums

Style: jazz, smooth jazz, bossa nova influence, sophisticated, late-night, intimate
Mood: sophisticated, romantic, intimate, melancholic, smooth
Vocals: male baritone, smooth, breathy, intimate, scat improvisation
Tempo: 100-140 BPM, swing feel, brushes on drums
Special: grand piano, saxophone, upright bass, brush drums, jazz harmonies, walking bass line
```

### 模板 14：蓝调 Blues

```text
[Intro] electric guitar riff, 12-bar
[Verse 1] gritty male vocal, raw, emotional
[Hook] gritty vocal, soulful, call-and-response
[Verse 2] gritty vocal, narrative, building
[Hook] gritty vocal, soulful, with harmonica
[Bridge] stripped back, harmonica solo
[Final Hook] gritty vocal, full power, with new line
[Outro] fading, electric guitar

Style: blues, Chicago blues, 12-bar blues, soulful, raw, electric
Mood: soulful, gritty, melancholic, raw, storytelling
Vocals: male baritone, soulful, gritty, emotional, call-and-response
Tempo: 70-100 BPM, 12-bar blues structure, shuffle feel
Special: electric guitar, harmonica, organ, walking bass, soulful piano, raw production
```

### 模板 15：古典管弦

```text
[Intro] strings, soft piano
[Verse 1] choir (optional), building
[Pre-Chorus] building intensity, full orchestra
[Hook] full orchestra, choir, climactic
[Verse 2] strings, building
[Hook] full orchestra, climactic
[Bridge] piano solo, intimate
[Final Hook] full orchestra + choir, maximum
[Outro] fading, solo cello

Style: orchestral, cinematic, [epic/romantic/dramatic], film score, Hans Zimmer style
Mood: epic, dramatic, romantic, melancholic, cinematic
Vocals: choir (optional), operatic soprano, layered choir harmonies
Tempo: 可变 60-120 BPM, dynamic swells, cinematic pacing
Special: full symphony orchestra, strings, brass, choir, timpani, harp, cinematic build
```

### 模板 16：治愈氛围

```text
[Intro] soft synth pad
[Verse 1] ethereal whisper vocal, intimate, ambient
[Hook] ethereal vocal, breathy, dreamy
[Verse 2] ethereal vocal, ambient, building slightly
[Hook] ethereal vocal, breathy, with piano
[Bridge] piano solo, ambient texture
[Final Hook] ethereal vocal, climactic (soft)
[Outro] fading, nature sounds

Style: ambient, [sleep/meditation/focus/nature healing], peaceful, ethereal, lo-fi
Mood: peaceful, ethereal, dreamy, healing, nostalgic
Vocals: female soprano, ethereal whisper, breathy, intimate (optional, can be instrumental)
Tempo: 50-80 BPM 或 无明显节奏, ambient flow
Special: soft synth pads, nature sounds (rain/forest/ocean), piano, lo-fi aesthetic, binaural beats (optional)
```

### 7 扩展模板使用建议

- **中文歌优先 9 核心**：流派 1-9 已覆盖中文场景
- **借鉴 1-2 元素**：7 扩展的制作/BPM/乐器可挪到中文歌里
- **全英文场景**：直接用 7 扩展，参考模板 10-16
- **5 维度自检**：跟 9 核心共用 7 步自检流程（见 §七）
- **跨流派 hybrid**：主流派用 9 核心，副流派借 7 扩展的 1-2 个制作元素

---

---

## 十、扶摇融合 3 增强（2026-06-28）

> **来源**：[扶摇 AI 音乐编曲实战指南 v3.0](/Users/mima0000/Desktop/扶摇/AI音乐编曲实战指南v3.0.md) §一/§三 + SUNO 教程 V2 §C
> **作用**：补 v2 模板在"节奏感""动态设计""综合模板"三块的相对薄弱
> **关系**：跟 §三（6 高级技巧）互补，不是替代

### 10.1 节奏感关键词（避免平庸）

> **核心原则**：避免 `medium slow tempo` 或 `emotional` 这种空泛词，必须用节奏感关键词驱动模型

**必备关键词**：
- `driving rhythm` (推进感)
- `pulsating drums` (脉冲式鼓点)
- `syncopated beat` (切分律动)
- `groovy` (律动感)
- `explosive anthemic chorus` (颂歌感的爆发副歌)
- `tight rhythm section` (紧凑节奏组)

**实战应用**：在 §二 模板 1-9 和 §九 模板 10-16 的 `Special:` 行里，至少加 1-2 个节奏感关键词。例如：
- 原：Special: piano intro, distorted guitars, erhu
- 改：Special: piano intro, distorted electric guitars, driving rhythm, erhu accents

### 10.2 6 种"静" + Build-Up→Drop 公式

> **核心公式**：**Quiet 是 Loud 的前提，没有静就没有爆**

**6 种"静"**：

| # | 类型 | 做法 | 示例 |
|---|------|------|------|
| 1 | **Intro 静** | 只用 1-2 件乐器 | 只有钢琴+人声 |
| 2 | **Pre-Chorus 静** | 撤掉鼓组，只留人声 | 屏息感，为爆发蓄力 |
| 3 | **Bridge 静** | 减少乐器，换主歌配置 | 喘息，重新积累 |
| 4 | **乐句间静** | 句尾留白，不填满 | 呼吸感，不拥挤 |
| 5 | **Drop 前静** | 爆发前 1-2 小节安静 | 制造张力，最常用 |
| 6 | **尾奏静** | 渐弱到只剩 1 件乐器 | 结束感，不突兀 |

**Build-Up → Drop 三步公式**（动态设计最关键）：

```
Step 1 - Build-Up（Pre-Chorus 结尾）：
  - 鼓组：16 分音符 Hi-hat 加速
  - 贝斯：逐渐爬升
  - 人声：音高逐渐拉高

Step 2 - Breath（爆发前静默）：
  - 时长：1-2 小节
  - 乐器：只剩 1 件（钢琴或人声）
  - 效果：屏息感，张力到极限

Step 3 - Drop（Chorus 爆发）：
  - 鼓组：底鼓+军鼓重拍进入
  - 贝斯：下坠，制造冲击感
  - 人声：音高达到最高点
  - 和声：全开
  - 情绪：完全释放
```

**模板集成建议**：
- 在 §二/§九 模板的 `[Pre-Chorus]` 行加 `building to drop`（EDM/Hip-Hop 必备）
- 在 `[Hook]` 行加 `explosive anthemic chorus` 或 `full energy drop`
- 在 `[Bridge]` 行加 `stripped back, breakdown`（跟 §二的 6 高级技巧 4 段落结构呼应）

### 10.3 终极提示词模板（高精度 · 综合版）

> **整合 5 维度 + 节奏感 + 动态 + 结构 + 关键情感时刻**

```text
[语言] [风格/母题] [核心情绪] [节奏感描述] [音色描述] 
(featuring [核心乐器] and [次要乐器]),
[BPM/Tempo],

Structure: 
  Intro (4s) -> Verse 1 (16s) -> Pre-Chorus (8s) -> Explosive Chorus (24s) 
  -> Verse 2 (16s) -> Chorus × 2 (24s) -> Bridge (10s) 
  -> Final Chorus (30s, with new line) -> Outro (4s, fading).

Key emotional moment: Build-Up (停顿) -> Drop (爆发).
```

**填写示例（流行情歌 + 4 静设计）**：
```text
Chinese pop ballad, love & loss, melancholic, driving rhythm, male baritone emotional
(featuring grand piano and strings),
75 BPM, half-time feel,

Structure:
  Intro (4s, piano only) -> Verse 1 (16s, soft) -> Pre-Chorus (8s, Pre-Chorus 静) 
  -> Explosive Chorus (24s, full band) 
  -> Verse 2 (16s, building) -> Chorus × 2 (24s) 
  -> Bridge (10s, Bridge 静, stripped back) 
  -> Final Chorus (30s, with new line) -> Outro (4s, piano fade).

Key emotional moment: Build-Up (Pre-Chorus 末 1-2 小节) -> Drop (Chorus 鼓组重拍).
```

**v2 自检新增 3 项**（配合 §七）：
- [ ] Special 里有 ≥ 1 个节奏感关键词？
- [ ] 至少 1 个"静"被显式设计（Pre-Chorus 静 / Bridge 静 / Drop 前静）？
- [ ] Hook 行包含 `explosive anthemic chorus` 或 `full energy drop`（动态爆发）？

---

## 十一、7 中文特殊类型 Suno 模板（funk/蒸汽波/粤语/对唱/戏曲/英文摇滚/Phonk · 2026-06-30 新增）

> **来源**：
> - AGENTS.md §特殊歌曲生成指南（对唱/戏曲/粤语/气口/英文摇滚/古风/phonk）
> - [风格提示词模板.md](../模板/风格提示词模板.md) 现成的 4 个（戏腔/Phonk/英文摇滚/对唱）
> - [特殊歌曲生成指南.md](特殊歌曲生成指南.md) 操作流程（"怎么做"）
> - 用户 2026-06-30 补充：funk/蒸汽波
>
> **与 §九 的关系**：
> - §九 7 扩展 = **国际化流派**（Pop/EDM/Hip-Hop/Jazz/Blues/Classical/Ambient）— 适合纯英文/借鉴 1-2 元素
> - §十一 7 中文特殊 = **中文场景特殊类型**（funk/蒸汽波/粤语/对唱/戏曲/英文摇滚/Phonk）— 适合中文创作直接用
> - **总模板数：9 核心 + 7 国际扩展 + 7 中文特殊 = 23 个**
>
> **与 特殊歌曲生成指南.md 的关系**：
> - 特殊歌曲生成指南 = **操作流程**（歌词规范 / Persona 调用 / 修正方法）
> - §十一 = **完整 Suno prompt 模板**（5 维度 + 段落结构）
> - 两者互补：用 §十一 拿模板，用 特殊歌曲生成指南 看操作

---

### 模板 17：Funk 放克

> **核心特征**：切分律动 + slap bass + 铜管点缀 + 复古 groove
> **BPM**：95-115（慢速 funk 80-95）
> **中文落地**：用 70s 复古迪斯科 vibe 写都市/舞池/解压场景

```text
[Intro] slap bass riff, brass stab
[Verse 1] smooth male vocal, conversational, tight groove
[Pre-Chorus] building intensity, syncopated rhythm
[Hook] powerful vocal, infectious groove, full band hit
[Verse 2] smooth male vocal, narrative, dancing delivery
[Pre-Chorus] building, syncopated
[Hook] powerful vocal, full groove, with horn section
[Bridge] stripped back, drum break, building
[Final Hook] powerful vocal, climactic, extended groove
[Outro] fading, slap bass fade

Style: funk, retro funk, 70s funk revival, groovy, syncopated
Mood: groovy, danceable, confident, playful, sweaty
Vocals: male baritone, smooth, conversational, rhythmic delivery, falsetto ad-libs
Tempo: 95-115 BPM, syncopated 16th note rhythm, four-on-the-floor kick
Special: slap bass, horn section (trumpet/sax), wah-wah guitar, tight drums, clavinet, chicken-scratch guitar
```

**中文创作适配**：
- 主题建议：都市解压 / 跳舞 / 自嘲式社交 / 复古怀旧
- 押韵建议：强韵（ang/ong/eng）匹配节奏切分
- 平台建议：抖音（funk 在短视频"解压"赛道流量大）

---

### 模板 18：Vaporwave 蒸汽波

> **核心特征**：慢速合成器 + 复古 80s 美学 + 降调采样 + lo-fi 失真
> **BPM**：60-85（半速感）
> **中文落地**：用 chillwave 写夜店 / 城市孤独 / 数字怀旧

```text
[Intro] chopped vocal sample, reverb-heavy synth pad
[Verse 1] breathy male vocal, distant, lo-fi aesthetic
[Pre-Chorus] building slowly, synth arpeggio rising
[Hook] ethereal vocal, dreamy, slow-burn release
[Verse 2] breathy vocal, narrative, hazy
[Pre-Chorus] building, arpeggio
[Hook] ethereal vocal, dreamy, with slow drum machine
[Bridge] ambient breakdown, tape hiss, no vocals
[Final Hook] ethereal vocal, climactic (soft), chopped
[Outro] fading, vinyl crackle, slow reverb tail

Style: vaporwave, chillwave, lo-fi synthwave, retro 80s aesthetic, slowed
Mood: nostalgic, dreamy, melancholic, surreal, late-night
Vocals: male tenor, breathy, distant, lo-fi filtered, occasional pitch-shifted
Tempo: 60-85 BPM, half-time feel, slow drum machine, gated reverb
Special: chopped and pitched samples, 80s synth pads (DX7/Juno), tape hiss, vinyl crackle, slow-reverb vocals
```

**中文创作适配**：
- 主题建议：城市夜归 / 数字孤独 / 90s 怀旧 / 商场/霓虹意象
- 押韵建议：松散押韵（匹配 vaporwave 朦胧感）
- 平台建议：网易云（深夜场景）/ B 站（MV 视觉化潜力）

---

### 模板 19：粤语 Cantopop

> **核心特征**：粤语音色 + 90s/00s 港式 ballad 配器 + 旋律深情
> **BPM**：65-85
> **中文落地**：用粤语口语化表达写怀旧 / 都市情缘 / 港风
> **依赖**：参见 [特殊歌曲生成指南.md](特殊歌曲生成指南.md) §三（粤语歌词规范 + Persona）

```text
[Intro] clean electric guitar arpeggio, soft synth pad
[Verse 1] Cantonese male vocal, warm, narrative, mid-tempo
[Pre-Chorus] building intensity, layered strings
[Hook] soaring vocal, emotional, full band release
[Verse 2] Cantonese vocal, narrative, building
[Pre-Chorus] building, strings swell
[Hook] soaring vocal, emotional climax, Cantonese phrasing
[Bridge] piano solo, intimate, Cantonese vocal ad-lib
[Final Hook] soaring vocal, climactic, with new line
[Outro] fading, clean guitar

Style: Cantopop, Hong Kong ballad, 90s Cantopop revival, Cantonese, emotional
Mood: nostalgic, romantic, melancholic, warm, late-night Hong Kong
Vocals: male tenor, Cantonese pronunciation, warm, conversational with belting, slight vibrato
Tempo: 65-85 BPM, moderate, downtempo ballad
Special: clean electric guitar, soft synth pads, strings, piano, 90s HK pop production
```

**中文创作适配**：
- **歌词必须用粤语**（非普通话）："静静望住个天" 而非"静静看着天空"
- 韵脚用开口音（ang/ong）更自然
- AI 转换流程：普通话歌词 → 指定"粤语书写风格" → 人工核查地道性
- 主题建议：港式怀旧 / 都市情缘 / 茶餐厅 / 维港夜景
- 平台建议：网易云（粤语歌受众稳定）/ YouTube（国际化）

---

### 模板 20：男女对唱 Duet

> **核心特征**：男女声对话 + 和声 + emmo pop 情绪基调
> **BPM**：70-85
> **中文落地**：情感对话 / 异地恋 / 分手 / 父女/母子亲情
> **依赖**：参见 [特殊歌曲生成指南.md](特殊歌曲生成指南.md) §一（歌词第一行 `do it duet` + 风格标签加 `duet`）

```text
[intro]
(soft piano + strings, building slowly)
[Verse 1] deep male vocal, emotional, solo male verse
[Pre-Chorus] male vocal, building to female response
[Verse 2] sweet female vocal, duet response, answering male
[Chorus] male and female duet, harmonized chorus, emotional climax
[Bridge] call and response, male then female, building together
[Final Chorus] male and female duet, soaring, layered harmonies
[Outro] fading, piano and strings

Style: emo pop, duet, downtempo, romantic, emotional dialogue
Mood: emotional, bittersweet, romantic tension, intimate, cathartic
Vocals: deep male vocal + sweet female vocal, duet harmony, call-and-response
Tempo: 70-85 BPM, moderate downtempo, half-time feel
Special: duet throughout, harmonic contrast between male and female, layered harmonies in chorus
```

**中文创作适配**：
- **歌词第一行必须加 `do it duet` 标记**
- **风格标签必须加 `duet` 关键词**
- 男声：`deep male vocal`；女声：`sweet female vocal`
- 通常将歌词**后四句**分配给女声，形成对话效果
- 成功率 40-60%，需多次"抽卡"
- 主题建议：异地恋对话 / 分手前最后一晚 / 父女离家 / 母子送别

---

### 模板 21：戏曲 Peking Opera Crossover

> **核心特征**：文言文歌词 + 戏腔 + 头腔共鸣 + 假声
> **BPM**：65-80
> **中文落地**：用文言文写历史/江湖/仙侠/宫廷
> **依赖**：参见 [特殊歌曲生成指南.md](特殊歌曲生成指南.md) §二（文言文格式 + 语气词 + 头腔/假声参数）
> **覆盖关系**：v2 §二 模板 8（戏曲戏腔派）已存在；本模板补充**完整 Suno prompt 结构**

```text
[Intro] guqin solo, bamboo flute, slow dramatic
[Verse 1] opera crossover male vocal, falsetto, head resonance, classical Chinese
[Pre-Chorus] building, traditional percussion entering
[Hook] powerful vocal, belting with falsetto, dramatic crossover
[Verse 2] opera crossover vocal, narrative, traditional phrasing
[Hook] powerful vocal, dramatic, with guzheng and erhu
[Bridge] pipa solo, intimate, vocal improvisation
[Final Hook] powerful vocal, full crossover climax, with choir
[Outro] fading, guqin single note

Style: Chinese traditional music, Peking opera crossover, Chinese folk, dramatic
Mood: dramatic, emotional, classical Chinese atmosphere, heroic, melancholic
Vocals: opera crossover vocal, head resonance, falsetto, liu yong.d style, classical Chinese pronunciation
Tempo: 65-80 BPM, slow, dramatic pacing
Special: guqin, pipa, erhu, bamboo flute, traditional percussion, liu yong.d style, classical Chinese
```

**中文创作适配**：
- **歌词必须使用文言文格式**（非现代白话）
- 必含语气词（呀哈/哎/啊呀）
- AI 改写示例："我们似乎都失去了人格" → "浮世百态，哪似戏中曲折"
- Persona：`wyy陈易狄 style` + `[Head Resonance]` + `[Falsetto]`
- 主题建议：江湖侠客 / 仙侠 / 宫廷权谋 / 历史咏叹

---

### 模板 22：English Rock 英文摇滚（Heavy Rock 增强版）

> **核心特征**：失真电吉他 + 重鼓 + 撕裂 belting + build-up
> **BPM**：140-180
> **中文落地**：**不推荐纯中文**（Suno 英文摇滚 + 中文咬字差），建议**英文版歌词**或**全英文副歌 + 中文主歌混合**
> **覆盖关系**：v2 §二 模板 9（英文摇滚派）已存在；本模板补充**重摇滚/金属分支**（heavy rock / metal / death metal）

```text
[Intro] distorted guitar riff, heavy drum fill
[Verse 1] male rock vocal, powerful, raw delivery
[Pre-Chorus] building intensity, double bass drums, guitar feedback
[Hook] male vocal with hysterical belting, intense, wall of sound
[Verse 2] male rock vocal, narrative, building
[Hook] male vocal, hysteria, full metal attack
[Bridge] stripped back, clean guitar, vocal solo, building
[Final Hook] male vocal, full hysteria, maximum metal
[Outro] fading, guitar feedback

Style: heavy rock, kv.metal, beatcore, death metal, alternative metal
Mood: aggressive, dark, intense, powerful, cathartic, rebellious
Vocals: male metal vocal, madness, hysterical, powerful, raw, belting
Tempo: 140-180 BPM, fast, aggressive, double-time feel
Special: distorted electric guitars, heavy drums, double bass, build-up, instrumental solo, guitar feedback
[End]
```

**中文创作适配**：
- **强烈建议全英文歌词**（Suno 英文摇滚的中文咬字率低）
- 中文 hybrid 模式：主歌中文 + 副歌英文
- 主题建议：反抗 / 释放 / 自我毁灭 / 内心撕裂
- 平台建议：YouTube（英文摇滚流量）/ B 站（摇滚生态）/ 网易云（摇滚标签受众）

---

### 模板 23：Phonk 抖音爆款

> **核心特征**：808 重低音 + 切分 hi-hat + 暗色 trap + 抖音流量密码
> **BPM**：140-150（half-time groove 70-75）
> **中文落地**：用说唱 / 暗黑美男 / 解压赛道
> **覆盖关系**：[风格提示词模板.md](../模板/风格提示词模板.md) §三 已有；本模板补充**Suno V5 字符优化版 + 段落结构**

```text
[Intro] 808 bass hit, dark synth stab
[Verse 1] rap vocal, phonk style, aggressive, dark delivery
[Pre-Chorus] building, hi-hats accelerating
[Hook] phonk chorus, hard hitting 808 drop, half-time groove
[Verse 2] rap vocal, narrative, aggressive
[Hook] phonk chorus, hard hitting
[Bridge] stripped back, vocal chop, building to drop
[Final Hook] phonk chorus, full energy, with new line
[Outro] fading, 808 sub bass fade

Style: phonk, trap phonk, dark phonk, hardstyle, drift phonk
Mood: aggressive, street, powerful, hype, dark, masculine
Vocals: rap vocal, hard phonk delivery, dark tone, aggressive
Tempo: 140-150 BPM, half-time groove feel (实际说唱节奏感 70-75 BPM), 808 sub bass heavy
Special: 808 bass, aggressive drums, phonk samples, dark synth, hi-hats, distorted 808
```

**中文创作适配**：
- **中文说唱 + Phonk 是 Suno 弱项**，需多次"抽卡"
- 主题建议：暗黑 / 解压 / 跑车 / 街道 / 男性荷尔蒙
- 押韵建议：密集双押/三押（匹配 Phonk 切分节奏）
- 平台建议：抖音（Phonk 是流量密码）/ 快手 / B 站

---

### 7 中文特殊模板使用建议

**A. 与 v2 §九 7 国际扩展的边界**：

| 维度 | §九 7 国际扩展 | §十一 7 中文特殊 |
|------|--------------|----------------|
| 适用场景 | 纯英文 / 国际化 / 借鉴 1-2 元素 | 中文创作 / 中文特殊题材 / 直接用 |
| 中文咬字 | 差（不适合中文主歌词）| 已优化（粤语/对唱/戏曲已含中文特殊处理）|
| 项目内已用 | 借鉴 #11/12/15（散场戏、双生戏等）| 0 首（待首次落地）|
| 决策建议 | **跨语言 / 国际化优先**| **中文创作优先**|

**B. 7 中文特殊的选择决策树**：

```
你的中文歌是什么类型？
├─ 现代流行/抒情/摇滚 → 用 v2 §二 模板 1-9（9 核心）
├─ 都市/舞池/复古 groove → 模板 17 Funk
├─ 城市孤独/数字怀旧/深夜 → 模板 18 Vaporwave
├─ 港风怀旧/粤语 → 模板 19 粤语（**必走粤语**）
├─ 男女对话/亲情对话 → 模板 20 Duet
├─ 历史/江湖/仙侠/文言文 → 模板 21 戏曲
├─ 英文摇滚/纯英文 → 模板 22 English Rock
└─ 抖音爆款/解压/暗黑说唱 → 模板 23 Phonk
```

**C. 与 [特殊歌曲生成指南.md](特殊歌曲生成指南.md) 的边界**：

- **§十一（本文）**：完整 Suno prompt 模板（5 维度 + 段落结构）— **拿来就用**
- **特殊歌曲生成指南**：操作流程（歌词规范 / Persona / 修正方法）— **理解为什么**

**D. 项目内首次落地计划**（建议后续 A/B 实验）：

| 模板 | 主题建议 | 项目内未用原因 |
|------|---------|--------------|
| 17 Funk | 都市解压 / 复古迪斯科 | 9 核心 #5 戏谑自嘲可覆盖大部分场景 |
| 18 Vaporwave | 数字怀旧 / 城市夜归 | 9 核心 #3 白描叙事可覆盖 |
| 19 粤语 | 港风怀旧 | 项目以普通话为主，粤语需求待定 |
| 20 Duet | 异地恋 / 父女 | 需男女双 vocalist，制作复杂度高 |
| 21 戏曲 | 仙侠 / 江湖 | 9 核心 #8 戏曲戏腔派已有，但 Suno 模板更完整 |
| 22 English Rock | 纯英文 | 项目以中文为主，国际化待定 |
| 23 Phonk | 抖音爆款 | 与 9 核心 #1 都市摇滚有重叠 |

---

**v2 模板总数**：9 核心 + 7 国际扩展（§九）+ 7 中文特殊（§十一）= **23 个**

**v2 升级历史**：
- v1（2026-06-19）：9 核心
- v2.0（2026-06-28）：+ 7 国际扩展 = 16
- v2.1（2026-06-30）：+ 7 中文特殊 = 23
