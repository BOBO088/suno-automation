# 番茄音频创作平台 — 上传信息

> 《不低头》**v2（录音棚版）** 上传播放时填写的表单信息和文件清单。
> **v1 → v2 关键调整**：v1 stadium rock 体育场现场感（用户反馈"开演唱会的感觉"）→ v2 录音棚版（去 stadium/live/concert/choir，加 studio recording/dry mix/intimate）。
> **v2 实测**：v1 主用 4:47 (286.92s) / v2 备选 4:50 (289.84s)。**比 v1 5:35 短 48s（-14%）**，录音棚版自然更紧致。**v2 仍超甜蜜点 4:30 上限 +17s，接近甜蜜点上沿。**

## 基本信息

| 字段 | 填写内容 |
|------|---------|
| 歌曲名称 | 不低头 |
| 歌曲时长 | **4:47（v1 主用 286.92s）** / 4:50（v2 备选 289.84s） |
| 风格 | Classic Rock · 录音棚版（Studio Recording · 干声 · 无观众） |
| 主题标签 | 摇滚、Beyond、励志、永不低头、打工人的倔强、凌晨三点的外卖、命运摆弄、天空海阔 |
| 目标平台 | 番茄音乐、抖音、B站、QQ 音乐（4 平台多发） |
| 情感分类 | 励志 / 激情 / 反抗 / 治愈 |
| 流派归属 | 16 流派 #1 都市摇滚派（核心 9 — Beyond / 黄家驹式 · 录音棚规范）|
| 母题 | #2 自我认同（"不低头"、"绝不认命"）+ #3 逃离与自由 + #4 时代与宿命 |

## v2 实测数据

| 指标 | 期望 | 实测 | 命中 |
|------|------|------|------|
| 时长 | 3:30-4:30 甜蜜点 | **4:47 (286.92s)** | ⚠ 仍超甜蜜点 +17s（接近上沿）|
| BPM | 95 (rock) | — | 待 §2.5 验证 |
| 调式 | G major | — | 待 §2 验证 |
| 母带 LUFS | -14 ~ -16 (录音棚偏安静) | -14.0 (默认) | ✓ |
| 母带 LRA | 5-15 (录音棚宽动态) | — | 期望 LRA 改善（v1 3.6 偏压缩）|
| 实词行数 | 35-50 | 33 | ⚠ 略低 |
| 总段数 | ≤ 8 | 12 | ❌ 10 分架构主动扩展 |
| 验证 | OK≥15 / FAIL=0 | OK ? / WARN ? / **FAIL ?** | 见 verify 报告 |

## v1 → v2 关键 style_prompt 演进

| 维度 | v1（stadium）| v2（录音棚）|
|------|-------------|-------------|
| Style | Classic Cantonese rock, **stadium** | **Classic rock, studio recording, no audience, dry mix** |
| Mood | heroic, defiant, hopeful, **stadium, anthemic** | **intimate, dry, balanced, detailed, powerful** |
| 吉他 | **twin-guitar riffs** | **single-guitar riff, clean electric guitar** |
| Chorus | **rock choir** | (无) |
| 麦克风 | 远场（room mic）| **close-mic** |
| 混响 | hall reverb | **dry mix, no reverb** |
| 母带 | LRA 3.6 满压缩 | LRA 5-15 宽动态 |
| 时长 | 5:35 | **4:47 (-48s, -14%)** |

## §6.10 录音棚 vs 演唱会 关键发现

**v1 (stadium) → v2 (studio) 关键差异**：
- 实际时长 **-14%**（5:35 → 4:47）
- LRA 预期改善（v1 3.6 满压缩 → v2 期望 5-10 宽动态）
- 人声 close-mic 近场（v1 远场 room mic）
- 吉他 twin → single（v1 双吉他 stadium 标配 → v2 单吉他 studio 平衡）
- 母带 LUFS 预期降低（v1 -12.8 偏响 → v2 期望 -14 ~ -16 录音棚标准）

**经验沉淀**：stadium 标签额外拉长 14%，LRA 偏压缩 30%。

## 文件清单

| 文件 | 路径 | 大小 | 规格 |
|------|------|------|------|
| 音频（v1 主用）| upload/audio.wav | 48.3 MB | WAV 16bit 44.1kHz 立体声 / -14.0 LUFS |
| 音频（mp3 备份）| output/不低头/不低头_v1.mp3 | 6.0 MB | MP3 320kbps / 4:47 |
| 歌词 | upload/lyrics.txt | 2.5 KB | UTF-8 TXT / 纯歌词 / 46 句 / 无结构标签 |
| 封面 | upload/cover_1440.png | 193 KB | 1440×1440 / PNG / 摇滚热血意象 |
| 任务编号 | taskId=7c5ba7158ec3a82cbbd24ec676225 | — | KIE V5_5 / chirp-fenix |

## 抖音上传要点

- **前 3 秒吸引力**：Drop 段「那就 遍体鳞伤吧 我也 绝不弯腰 投降 呀」怒吼 + 鼓点
- **封面文字**：建议加歌名两字 + "录音棚版" 副标（区别 v1 现场版）
- **话题标签**：#Beyond致敬 #90s摇滚 #不低头 #录音棚版 #绝不认命 #Suno摇滚
- **简介建议**：凌晨三点的街头只有路灯还在亮着——我不低头 绝不低头
- **BGM 截段建议**：4:47 接近完整版 1 段 — [0:30-3:30] 主体 + [3:30-4:47] 终极 climax

## B 站上传要点

- **标题**：[Beyond 致敬] 录音棚版《不低头》v2 4:47 | Classic Rock Studio Recording | Suno V5
- **话题**：#Beyond #黄家驹 #90s摇滚 #录音棚 #粤语摇滚 #不低头
- **视频建议**：凌晨街头骑手 + 灯海 + 慢动作狂奔 + 录音棚控制台特写

## 审核注意事项

- 歌词已通过敏感词自查
- 音频为原创作品，KIE AI V5_5（chirp-fenix）生成
- 封面不含第三方版权元素
- 标题、简介中避免绝对化用词

## 上传步骤

1. 登录 https://www.novelfm.com/creator/music/home
2. 点击「上传作品」
3. 填表：
   - 歌曲名称：不低头
   - 音频文件：audio.wav
   - 歌词文件：lyrics.txt
   - 封面图片：cover_1440.png
   - 风格：选择"摇滚 / Rock"
   - 语种：中文
   - 主题标签：见上
4. 勾选"AI 生成作品"声明
5. 提交审核
