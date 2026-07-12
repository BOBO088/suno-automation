# KIE AI Suno API 调用指南

> 来源：https://docs.kie.ai/suno-api/generate-music
> 实测验证：output/不屈/ + output/夏夜/（V5_5 模型，taskId 4779aae5... / b1f62a7d...）
> API Key 存储于本地 .env 的 `KIE_API_KEY`，**严禁在代码、日志、回答中硬编码或回显**。

---

## 1. 三个核心端点

| 用途 | 方法 | 端点 |
|------|------|------|
| 生成音乐 | POST | `https://api.kie.ai/api/v1/generate` |
| 查询任务状态（轮询） | GET | `https://api.kie.ai/api/v1/generate/record-info?taskId=xxx` |
| 获取时间轴歌词 | POST | `https://api.kie.ai/api/v1/generate/get-timestamped-lyrics` |

**认证**：`Authorization: Bearer {KIE_API_KEY}`（从 .env 读取）

---

## 2. 生成音乐 — POST /api/v1/generate

### 2.1 必填参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `customMode` | boolean | `true`=自定义模式；`false`=简化模式 |
| `instrumental` | boolean | `true`=纯器乐；`false`=有歌词 |
| `model` | string | V4 / V4_5 / V4_5PLUS / V4_5ALL / V5 / V5_5 |
| `callBackUrl` | string | 回调 URL（**实测服务器强制要**，传占位或本地 URL 都行，公网访问不到也无妨） |
| `prompt` | string | 歌词（customMode=true 且 instrumental=false 时必填） |
| `style` | string | 风格描述（customMode=true 时必填） |
| `title` | string | 歌曲标题（customMode=true 时必填，最长 80 字符） |

### 2.2 选填参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `vocalGender` | string | `m`=男声，`f`=女声（不保证严格遵循） |
| `negativeTags` | string | 排除的风格，如 `"Heavy Metal, Upbeat Drums"` |
| `styleWeight` | number | 风格遵循强度，0~1 |
| `weirdnessConstraint` | number | 创意偏离度，0~1 |
| `audioWeight` | number | 音频特征权重，0~1 |
| `personaId` | string | Persona/Voice ID（仅 V5/V5_5） |

### 2.3 字符限制（按模型）

| 模型 | prompt 限制 | style 限制 |
|------|------------|------------|
| V4 | 3000 字符 | **200 字符**（中文 prompt 容易被砍） |
| V4_5 / V4_5PLUS / V4_5ALL | 5000 字符 | 1000 字符 |
| V5 / V5_5 | 5000 字符 | 1000 字符 |
| 非自定义模式 | 500 字符 | — |

> 实测：V4 的 200 字符 style 限会让中文风格描述被截断；**推荐 V5_5**（不屈/夏夜都用它，modelName=chirp-fenix）。

### 2.4 响应

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "taskId": "5c79****be8e"
  }
}
```

提交成功不代表生成完成，需通过轮询或回调获取结果。

---

## 3. 查询任务状态 — GET /api/v1/generate/record-info

### 3.1 查询参数

- `taskId`（必填）：生成接口返回的 taskId

### 3.2 状态机（实测）

```
PENDING → TEXT_SUCCESS → FIRST_SUCCESS → SUCCESS
                                      ↘ (FAILED 系列)
```

| status | 含义 | 有 audio? |
|--------|------|-----------|
| `PENDING` | 排队中 | ❌ |
| `TEXT_SUCCESS` | 歌词生成完成 | ❌ |
| `FIRST_SUCCESS` | 第一首生成完成 | ❌ |
| `SUCCESS` | **全部生成完成（可下载）** | ✅ |
| `CREATE_TASK_FAILED` | 任务创建失败 | — |
| `GENERATE_AUDIO_FAILED` | 音频生成失败 | — |
| `SENSITIVE_WORD_ERROR` | 含敏感词被过滤 | — |

> **不要**用 `status==SUCCESS` 当作唯一判据：实测 SUCCESS 出现时 `response.sunoData` 已就绪；
> 经验上更稳的判据是 `has_audio = bool(response.get("sunoData"))`，与 status 解耦。

### 3.3 轮询节奏

- 最大频率：每任务每秒 3 次
- **建议间隔：15~30 秒**
- 文件保留：14 天
- 等待上限：建议 10 分钟

### 3.4 完整响应结构（实测不屈/夏夜）

```json
{
  "code": 200,
  "data": {
    "taskId": "b1f62a7d3d403785d16fe8ebda87bed0",
    "param": "<请求体 JSON 字符串>",
    "response": {
      "taskId": "b1f62a7d3d403785d16fe8ebda87bed0",
      "sunoData": [
        {
          "id": "21e43328-3a7e-4a86-87a3-b48ea90c41f6",
          "audioUrl": "https://tempfile.aiquickdraw.com/r/xxxx.mp3",
          "sourceAudioUrl": "https://tempfile.aiquickdraw.com/r/xxxx.mp3",
          "streamAudioUrl": "https://musicfile.kie.ai/...",
          "sourceStreamAudioUrl": "https://cdn1.suno.ai/21e43....mp3",
          "imageUrl": "https://musicfile.kie.ai/...jpeg",
          "sourceImageUrl": "https://cdn2.suno.ai/image_xxxx.jpeg",
          "prompt": "...",
          "modelName": "chirp-fenix",
          "title": "夏夜",
          "tags": "...",
          "createTime": 1781176876262,
          "duration": 176.4
        }
      ]
    },
    "status": "SUCCESS",
    "type": "chirp-fenix",
    "operationType": "generate",
    "errorCode": null,
    "errorMessage": null,
    "createTime": 1781176714000
  }
}
```

> **关键坑**：音频 URL 在 `data.response.sunoData[].audioUrl`，**不是** `data.sunoData`。
> 旧脚本（不屈/source/generate_v3.py）这个 bug 在 v3 修复版已纠正。

---

## 4. 下载音频 / 封面（实测踩坑）

### 4.1 音频 URL 优先级

| 字段 | 用途 | 防盗链 |
|------|------|--------|
| `sourceStreamAudioUrl` | cdn1.suno.ai 直链 | **免 Referer**（推荐） |
| `streamAudioUrl` | musicfile.kie.ai 转码流 | 需 Referer |
| `audioUrl` / `sourceAudioUrl` | tempfile.aiquickdraw.com 临时 | 需 `Referer: https://kie.ai/`（不传直下 403） |

**推荐策略**：`sourceStreamAudioUrl` 优先；失败回退到 `audioUrl` + `Referer: https://kie.ai/`。

### 4.2 封面 URL 优先级

`sourceImageUrl`（cdn2.suno.ai）免 Referer；`imageUrl` 需 Referer。
封面默认 **360×360 JPEG**（KIE Suno 标准缩略图），不满足番茄 1440×1440 上传要求，**必须升采样**：

```bash
# 推荐：sips 升采样（macOS 自带）
sips -z 1440 1440 source/cover_v1.png --out upload/cover_1440.png
# 备注：扩展名保持 .png，文件实际是 JPEG 字节，平台按真实格式识别
```

更优：用 imagegen 技能（OPENAI GPT Image 2）出原生 1440×1440 替换（需 OPENAI_API_KEY）。

---

## 5. 获取时间轴歌词 — POST /api/v1/generate/get-timestamped-lyrics

### 5.1 请求体

```json
{
  "taskId": "5c79****be8e",
  "audioId": "e231****-****-****-****-****8cadc7dc"
}
```

`audioId` 来自轮询响应中 `sunoData[].id`（不屈/夏夜都是 UUID 形式）。

### 5.2 响应

```json
{
  "data": {
    "alignedWords": [
      { "word": "[Verse]\nWaggin'", "success": true, "startS": 1.36, "endS": 1.79 }
    ],
    "waveformData": [0, 1, 0.5, 0.75],
    "hootCer": 0.38
  }
}
```

- `startS` / `endS`：单词/标签段起始/结束时间（秒）
- 纯器乐曲目不返回歌词数据
- **番茄平台不需要时间轴歌词**，LRC 不在交付范围；此接口主要服务于 B 站字幕/抖音卡拉 OK 模板

---

## 6. 回调机制

提交时传入 `callBackUrl`，系统三阶段回调：`text` → `first` → `complete`

```json
{
  "code": 200,
  "data": {
    "callbackType": "complete",
    "task_id": "2fac****9f72",
    "data": [{ "id": "...", "audio_url": "...", "title": "...", "duration": 198.44 }]
  }
}
```

- 超时：服务器须在 15 秒内返回 200
- 重试：连续 3 次失败后停止发送
- 幂等：同一 task_id 可能多次回调
- **实测本地 127.0.0.1:9876 起的 HTTP server 收不到**（公网访问不到），但不影响主流程——直接轮询 record-info 即可

---

## 7. 模型版本对照

| 模型 | 特点 | style 限制 | 时长上限 |
|------|------|-----------|---------|
| V4 | 咬字改善，稳定 | 200 字符（**易砍**） | 4 分钟 |
| V4_5 | 更快生成 | 1000 字符 | 8 分钟 |
| V4_5PLUS | 更丰富音色 | 1000 字符 | 8 分钟 |
| V4_5ALL | 综合 V4_5 系列 | 1000 字符 | 8 分钟 |
| V5 | 更强表现力 | 1000 字符 | — |
| V5_5 | 定制化（**实测推荐**） | 1000 字符 | — |

**中文场景推荐**：V5_5（不屈/夏夜都用它，modelName=chirp-fenix）。如中文咬字异常再退到 V4。

---

## 8. 常见错误码

| code | 含义 | 处理 |
|------|------|------|
| 401 | 认证失败 | 检查 API Key |
| 402 | 余额不足 | 充值 |
| 404 | 端点不存在 | 检查路径（注意是 `/api/v1/generate/record-info` 不是 `/api/v1/music/detail`） |
| **422** | **参数校验失败** | **检查 callBackUrl — 实测必填** |
| 429 | 频率超限 | 降低轮询频率 |
| 455 | 服务维护中 | 稍后重试 |

---

## 8.5 wav 转码（KIE 只返 mp3，本地 ffmpeg 转）

KIE 的 `/api/v1/generate` 响应里音频 URL 全是 `.mp3` 链接，没有 wav 选项。如果番茄硬要求 16bit/44100Hz/立体声 wav，**必须在本地用 ffmpeg 转码**。

### 命令

```bash
ffmpeg -y -i input.mp3 -ac 2 -ar 44100 -sample_fmt s16 output.wav
```

- `-ac 2`：立体声（双声道）
- `-ar 44100`：44.1 kHz 采样率
- `-sample_fmt s16`：16 bit 位深

### 经验值

- 176s mp3 → ~31 MB wav
- 转码速度约 1.4x 实时（macOS 本地 ffmpeg 8.1）
- wav 大约是 mp3 的 8–10 倍大小（番茄上限 50 MB 完全够用）

### 脚本里的入口

`scripts/generate_song.py` 已封装：

- 函数 `convert_to_wav(src, dst) -> bool`：返回 False 时回退 mp3
- CLI 参数 `--audio-format {wav,mp3}`，默认 `wav`
- 整理 `upload/` 时按 `args.audio_format` 走 wav / mp3 分支

### 注意事项

- ffmpeg 路径建议 `/opt/homebrew/bin/ffmpeg`（Apple Silicon Homebrew）
- 转码失败不会让流程中断，自动回退 mp3（番茄也吃 mp3）
- `scripts/verify_delivery.py` 已支持 audio.wav 和 audio.mp3，优先 wav

## 9. 复用的脚本

- 不屈：`output/不屈/source/generate_v3.py`（v3 修复版，逻辑已稳）
- 通用版：`scripts/generate_song.py`（封装 brief/lyrics/style 输入 + 轮询 + 下载 + 整理目录）

---

## 10. 历史 Bug 沉淀（来自不屈 v1/v2 修复）

1. **轮询端点错误**：`/api/v1/music/detail` 不存在 → 正确为 `/api/v1/generate/record-info`
2. **响应结构解析错误**：sunoData 在 `data.response.sunoData`，不是 `data.sunoData`
3. **音频 URL 防盗链**：`audioUrl` 直下 403 → 加 `Referer: https://kie.ai/` 或改用 `sourceStreamAudioUrl`
4. **callBackUrl**：文档说 optional，实测 422 强制要（传任意可解析 URL 即可）
5. **V4 style 限 200 字符**：中文 prompt 会被砍 → 改 V5_5
