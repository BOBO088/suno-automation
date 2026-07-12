# Suno 操作指南

来源：U 盘 AI 音乐/suno教程/ 目录下的系列笔记 PDF。

---

## 一、基础生成步骤

1. 打开 [Suno](https://suno.com)，登录账号
2. 点击 **Create** 进入创作界面
3. 在 **Song Description** 中输入 Style Prompt（风格提示词）
4. 在 **Lyrics** 中粘贴歌词（或让 AI 生成）
5. 选择模型版本（v3/v4）
6. 点击 **Create** 生成歌曲

---

## 二、模型版本差异（v3 vs v4）

| 特性 | v3 | v4 |
|------|-----|-----|
| 音质 | 基础 | 更清晰、更细腻 |
| 咬字 | 偶有错误 | 明显改善 |
| 中文支持 | 较差 | 更好 |
| 音乐复杂度 | 适中 | 更高 |
| 价格 | 标准 | 需付费 |

> **建议**：中文歌曲优先使用 v4 模型，减少错字。

---

## 三、中文咬字修正方法

### 方法1：Remaster（重新母带）
- 生成歌曲后，点击 **Remaster** 按钮
- 系统会用更新算法重新处理人声
- 对咬字有明显改善

### 方法2：修改歌词重唱
- 找到咬字错误的具体词句
- 修改歌词，将错误读音的字替换为同音字
- 重新生成

### 方法3：歌词分段控制
- 在 `[Verse]` 前加入 `，、`等标点引导换气
- 使用 `[Rap Verse]` 标签让 AI 用说唱方式处理难读字

---

## 四、翻唱（Cover）功能

1. 点击已有歌曲的 **...** 菜单
2. 选择 **Create Cover**
3. 上传人声音频（MP3/WAV）
4. Suno 会自动分析人声音色
5. 生成保留原唱音色的新歌曲
6. 可调整歌词和风格

---

## 五、Persona 功能（音色统一）

- **作用**：让同一角色在不同歌曲中保持相同音色
- **设置**：在 Settings 中保存角色音色模板
- **用法**：生成时选择对应 Persona，保持跨歌曲音色一致性

---

## 六、Extend 功能（续写）

1. 找到一首已有歌曲
2. 点击 **Extend** 按钮
3. 选择续写方向（前/后）
4. Suno 会自动补充后续段落
5. 适合创作长篇叙事歌曲

---

## 七、各类型歌曲生成技巧

### 古风歌曲
- Style Prompt 加入：`Chinese ancient style, guzheng, erhu, Chinese bamboo flute`
- 人声：`female mezzo with traditional Chinese folk tone, slight vibrato`
- 情绪：`melancholic, nostalgic, cinematic`

### 摇滚歌曲
- Style Prompt 加入：`rock electric guitar driving riffs`
- 人声：`male baritone with powerful belting`
- 情绪：`energetic, intense`

### 电子舞曲
- Style Prompt 加入：`EDM, 808 bass, synthesizer, drop, build-up`
- BPM：`140-150`
- 人声：`auto-tuned vocal, short staccato phrases`

### 抒情流行
- Style Prompt 加入：`pop ballad, piano, soft strings`
- 人声：`female soprano / male tenor, emotional, soft`
- BPM：`70-90`

---

## 八、常见问题

| 问题 | 解决方案 |
|------|----------|
| 咬字错误 | 改用 v4 或 remaster，或换同音字 |
| 生成超时 | 刷新页面重试，避开高峰期 |
| 歌词被截断 | 分段生成，用 Extend 续写 |
| 旋律重复 | 在 Style Prompt 中加 `[unique melody]` |
| 人声失真 | 降低 Style Prompt 中的效果器描述浓度 |
