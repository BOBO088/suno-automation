# Suno 高级提示词技巧（v1）

> 写于 2026-06-19。基于 5 首歌实战（野马/少年/粽香/给她）总结的 Suno V5_5 提示词技巧。

---

## 一、5 大流派 Suno 提示词模板（升级版）

### 模板 1：都市摇滚（Beyond 风）

```text
[Intro] melancholic piano, slow electric guitar arpeggio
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

Style: Chinese pop, modern pop ballad, TikTok-friendly, hook-driven, anthemic
Mood: emotional, nostalgic, hopeful, bittersweet, vulnerable
Vocals: male tenor, clean, warm, conversational style, with belting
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

Style: Chinese indie folk, Chinese singer-songwriter, intimate, conversational
Mood: reflective, melancholic, warm, nostalgic, authentic
Vocals: male baritone, soft, natural, conversational, with slight rasp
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
[Verse 1] sarcastic male vocal, conversational, ironic
[Pre-Chorus] building intensity, layered vocals
[Hook] emotional male vocal, belting, ironic to sincere shift
[Verse 2] sarcastic male vocal, more vulnerable
[Pre-Chorus] building intensity
[Hook] emotional male vocal, full release
[Bridge] stripped back, vulnerable
[Final Hook] emotional male vocal, climactic
[Outro] fading

Style: Chinese pop, pop rock, ironic, emotional
Mood: ironic, vulnerable, self-deprecating, bittersweet
Vocals: male baritone, conversational with belting, ironic delivery
Tempo: 75-90 BPM, mid-tempo
Special: piano, light drums, layered synths, modern pop production
```

---

## 二、6 个 Suno 高级技巧

### 技巧 1：Genre Blending（跨流派混合）

**直接拼流派**：
- `indie pop + trap`
- `chinese folk + rock`
- `R&B + hip-hop`
- `emo pop + electronic`

**实战经验**：直接拼流派比单一流派效果更好，能产生"独特感"。

### 技巧 2：Reference Artist Transfer（引用艺人）

Suno 支持 `[artist: NAME style]` 格式引用具体艺人：

```text
Style: Chinese pop, [artist: Eason Chan style], emotional, anthemic
```

**实战警告**：Suno 训练数据里**没有全部华语艺人**，引用要保守：
- 安全的：Eason Chan, Jay Chou, JJ Lin, Mayday
- 较安全的：毛不易, 薛之谦, 李荣浩, 周深
- 不一定支持：具体小众独立音乐人

### 技巧 3：Negative Prompts（负向提示词）

用 `-` 减号排除不需要的元素：

```text
-no autotune, -no electronic, -no heavy metal, -no EDM
```

**实战警告**：
- Suno V5 偶尔**忽略**负向提示词
- 同一首歌生成 2 次，结果可能不同
- 负向提示词对"避免某种风格"有用，对"避免某首歌的旋律"无用

### 技巧 4：Section Structure Tags（精确段落控制）

**比 `[Verse]` / `[Chorus]` 更精确的标签**：

| 标签 | 作用 |
|------|------|
| `[Intro]` | 纯器乐或人声引导 |
| `[Verse 1]` | 第一段主歌 |
| `[Verse 2]` | 第二段主歌（避免和 Verse 1 重复） |
| `[Pre-Chorus]` | 副歌前的过渡段（**重要！** 不是所有主歌都有） |
| `[Hook]` | 副歌（v1.1 推荐用 Hook 不用 Chorus）|
| `[Bridge]` | 桥段（转折） |
| `[Final Hook]` | 最后一次副歌（通常加料） |
| `[Outro]` | 结尾 |
| `[Instrumental Solo]` | 纯器乐独奏（**不要加 vocals**） |
| `[Spoken Word]` | 说白（如口白 Intro） |
| `[Soft Vocal Ad-libs]` | 软人声 ad-lib |

### 技巧 5：Vocal Personas（人声角色）

**指定人声风格**：

```text
Vocals: male baritone, raw raspy, emotional grit, conversational with belting
```

**人声风格词汇清单**：
- 性别：male / female / duet / child
- 音域：tenor / baritone / alto / soprano
- 质感：raw raspy / clean warm / breathy / throaty
- 唱法：conversational / belting / whispered / falsetto
- 情绪：emotional / sarcastic / intimate / powerful

**实战经验**：
- `raw raspy + belting` = 黄家驹/摇滚
- `clean warm + conversational` = 毛不易/民谣
- `conversational + belting` = 薛之谦/流行
- `breathy + intimate` = 王菲/抒情

### 技巧 6：Production Style 词汇（制作风格）

```text
Special: lo-fi, polished, vintage 80s, raw demo, modern production
```

**实战经验**：
- `lo-fi` = 低保真/抖音/独立
- `polished` = 商业级
- `vintage 80s` = 复古 80 年代
- `raw demo` = 原始 demo 风
- `modern production` = 现代制作

---

## 三、5 个常见陷阱（v1 实战发现）

### 陷阱 1：Suno 不按 BPM 期望生成

**现象**：写 70-80 BPM，Suno 生成 130-140 BPM。

**原因**：Suno 训练数据里 130-140 BPM 占大多数。

**解决**：
- 写明 `half-time feel` 或 `slow tempo`
- 在 Style 里强调 `downtempo, mid-tempo`
- 用 `driving tempo` 反向指定
- **接受事实**：Suno 偏中速，难以做出 70 BPM 的真慢歌

### 陷阱 2：V5 限 1000 字符

**现象**：Style prompt 超过 1000 字符被 422 拒绝。

**解决**：
- 砍掉重复的结构标签
- 简化形容词
- 移除 `the` `a` 等无意义词
- **保留所有功能词和具体乐器名**

### 陷阱 3：副歌时长失控

**现象**：副歌 4 句，Suno 生成长达 2 分钟。

**解决**：
- 副歌 4 句 + 显式 1 句 1 行
- 句间用换行断开，不要连在一起

### 陷阱 4：人声情绪不到位

**现象**：写 `emotional vocal`，Suno 生成平淡。

**解决**：
- 显式写 `powerful belting, emotional grit`
- 写明 `with dynamic build` 或 `climactic delivery`

### 陷阱 5：封面/题图风格

**现象**：封面风格不匹配歌曲情绪。

**解决**：
- KIE 返回的封面**自带情绪**，可以接受
- 也可以用 `imagegen` 技能自己生成（OpenAI GPT Image 2 / 第三方）
- 自定义时 prompt 包含：流派 + 情绪 + 主色调 + 主体

---

## 四、80% 流行歌水准的 Suno 提示词配方

```text
[Intro] <开场 3 秒钩子元素>
[Verse 1] <短句人声+场景>
[Pre-Chorus] <疑问/蓄力>
[Hook] <6+5+5+4 钩子>
[Verse 2] <继续叙事>
[Pre-Chorus] <升级>
[Hook] <重复>
[Bridge] <转折/缩短>
[Final Hook] <加料>
[Outro] <悬空>

Style: <流派1+流派2 blend>, <核心情绪>, <时代>
Mood: <情绪1>, <情绪2>, <情绪3>
Vocals: <人声细节>
Tempo: <BPM 范围>
Special: <乐器1>, <乐器2>, <关键音效>
```

**80% 达标的关键变量**：
1. **3 秒钩子**（最关键）— 前 3 行让人想听下去
2. **副歌 4 句结构**（6+5+5+4）— 节奏明显
3. **现代制作**（polished）— 不能 lo-fi
4. **人声 belting**（powerful）— 不能 whisper
5. **现代情绪**（bittersweet, vulnerable, hopeful）— 不能太戏剧化

---

## 五、v2 升级：8 个公式速查

| # | 公式 | 例子 | 来源 |
|---|------|------|------|
| 1-9 | （v1 的 9 个公式）| | v1 |
| 10 | 3 秒钩子 | 冲突/场景+反差/直接副歌 | 抖音派 |
| 11 | 副歌重复加料 | 第一次完整 4 句 + 第二次 3+1 | 商业派 |
| 12 | 时长控制 | 80-100 行 / 3-4 分钟 | 抖音派 |
| 13 | Genre Blending | 流派1 + 流派2 | Suno 技巧 |
| 14 | Reference Artist | [artist: NAME style] | Suno 技巧 |
| 15 | Negative Prompts | -no electronic, -no autotune | Suno 技巧 |
| 16 | Vocal Persona | 男/女/音域/质感/唱法 五维 | Suno 技巧 |
| 17 | Production Style | lo-fi / polished / vintage | Suno 技巧 |
