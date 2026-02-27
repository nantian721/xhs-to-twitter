---
name: xhs-to-twitter
description: |
  将小红书笔记一键改写为 Twitter/X 推文。

  核心能力：
  1. 提取小红书笔记正文 + 图片内容（视觉信息转文字）
  2. 分析图片中的关键信息（功能介绍、案例、数据等）
  3. 转换为 Twitter 线程格式（符合 280 字符限制）
  4. 算法优化（基于 Twitter 开源算法提升互动率）

  适用场景：
  - 小红书内容同步到 Twitter/X
  - 多平台内容分发
  - 中文内容出海

  触发词："小红书转推特"、"xhs to twitter"、"把这篇小红书改写成推文"
---

# 小红书 → Twitter/X 内容改写 Skill

## 概述

解决小红书（视觉导向）到 Twitter/X（文字导向）的内容转换难题。

**核心差异：**
| 平台 | 内容形式 | 核心载体 |
|------|---------|---------|
| 小红书 | 图片为主，正文为辅 | 视觉信息 |
| Twitter/X | 文字为主，图片为辅 | 文字信息 |

**因此必须：** 提取图片中的文字和关键信息，不能只看正文。

---

## 依赖 Skills

本 Skill 是编排型 Skill，依赖以下子 Skills：

1. **xhs-search-workflow** - 提取小红书笔记内容和图片 URL
2. **qwen-image** 或 **gemini-image** - 分析图片内容、提取文字
3. **content-wand** - 内容格式转换（小红书 → Twitter）
4. **twitter-algorithm-optimizer** - 算法优化

---

## 使用流程

### 输入

用户提供小红书笔记链接：
```
https://www.xiaohongshu.com/discovery/item/xxxxxxxx
```

### Step 1: 提取笔记内容

使用 `xhs-search-workflow` 提取：
- 笔记标题
- 笔记正文
- 图片 URL 列表

```bash
cd ~/.claude/skills/xhs-search-workflow
.venv/Scripts/python.exe scripts/fetch_note_texts.py \
  --url-file note_url.txt \
  --cookie "$XHS_COOKIE" \
  --no-env-proxy \
  --out note_content.json
```

### Step 2: 下载并分析图片

**下载图片：**
```bash
mkdir -p /tmp/xhs_images
curl -sL "图片URL" -o image1.webp
```

**分析图片内容（使用 Qwen）：**
```bash
cd ~/.claude/skills/qwen-image
export QWEN_API_KEY="your_key"
python scripts/analyze.py image1.webp image2.webp image3.webp \
  "提取所有文字内容，描述核心信息"
```

**图片分析重点：**
- 图片中的标题和正文
- 功能介绍、流程图、界面截图
- 数据、案例、用户反馈
- 任何视觉化的关键信息

### Step 3: 整合内容

将以下信息整合为完整内容源：

```
【小红书正文】
[原始正文]

【图片内容 1】
[提取的文字和描述]

【图片内容 2】
[提取的文字和描述]

【图片内容 3】
[提取的文字和描述]
```

### Step 4: Content-Wand 转换

使用 content-wand 逻辑转换为 Twitter 线程：

**转换原则：**
- 小红书「感性叙述」→ Twitter「直接陈述」
- 小红书「长段落」→ Twitter「短句分段」
- 小红书「表情符号」→ Twitter「🧵线程标记」
- 每条推文 ≤ 280 字符

**Twitter 线程结构：**
```
推文 1: 钩子（痛点/悬念）+ 🧵
推文 2-4: 核心内容（分点陈述）
推文 5-6: 案例/数据（证明价值）
推文 7: CTA（引导互动）+ 标签
```

### Step 5: Twitter Algorithm Optimizer 优化

基于 Twitter 开源算法优化：

**Real-graph（关注者互动）：**
- 使用社区内行话（HN、GitHub、arXiv）
- 提及具体数字（"50 条"、"24 小时"）
- 创造共鸣场景（"睡前刷到 2 点"）

**SimClusters（社区共鸣）：**
- 针对技术社区：强调效率、自动化
- 针对创业者：强调时间管理、信息差

**TwHIN（内容-用户匹配）：**
- 与个人身份标签匹配（开发者、效率工具用户）

**Tweepcred（权威性）：**
- 使用具体案例（Anthropic 事件、Flash Attention）
- 展示实战成果（"比任何人都了解全貌"）

---

## 输出格式

### 输出 1: 原始转换版本
```
推文 1/6:
[内容]

推文 2/6:
[内容]
...
```

### 输出 2: 算法优化版本
```
优化版推文 1/6:
[优化后的内容]

优化点：
- [具体优化理由]
```

### 输出 3: 对比分析
| 维度 | 小红书原文 | Twitter 改写 | 算法优化版 |
|------|-----------|-------------|-----------|
| 风格 | ... | ... | ... |
| 长度 | ... | ... | ... |
| CTA | ... | ... | ... |

---

## 示例

### 输入
小红书笔记：《用 OpenClaw 实现了个人信息推荐引擎》
- 正文：感性描述信息焦虑
- 图片：功能介绍、实际案例

### 输出

**原始转换：**
```
推文 1/6:
其实很早之前我就注意到...
```

**算法优化：**
```
推文 1/6:
睡前刷 HN 到 2 点
收藏 50 条，第二天看都不看

这种信息焦虑
我找到了解法

🧵
```

---

## 注意事项

1. **Cookie 配置**
   - 需要有效的小红书 Cookie（XHS_COOKIE）
   - Cookie 有效期通常为 4-7 天

2. **图片分析限制**
   - 依赖 Qwen/Gemini API，需要配置 API Key
   - 复杂图表可能需要人工确认

3. **内容版权**
   - 仅用于个人内容同步
   - 尊重原作者版权

4. **平台差异**
   - 小红书「姐妹/家人们」→ Twitter「I / You」
   - 小红书「种草」→ Twitter「Here's how」
   - 小红书多表情 → Twitter 简洁标点

---

## 扩展功能（未来）

- [ ] 支持 LinkedIn 格式转换
- [ ] 支持 Threads 格式转换
- [ ] 批量处理多篇笔记
- [ ] 自动发布到 Twitter（需 API）
- [ ] 保存用户写作风格偏好

---

## 相关 Skills

- xhs-search-workflow: 小红书数据提取
- qwen-image: 图片内容分析
- content-wand: 多平台内容转换
- twitter-algorithm-optimizer: 推文算法优化

---

## 版本历史

- v1.0.0 (2026-02-27): 初始版本，支持小红书 → Twitter 转换
