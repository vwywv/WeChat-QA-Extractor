---
status: ready-for-agent
labels: [ready-for-agent, afk]
created: 2026-06-16
---

## Parent

[PRD-001](/Users/vwywv/Public/WeChat-QA-Extractor/docs/issues/PRD-001-wechat-qa-extractor.md)

## What to build

封装 Vision 框架的 `VNRecognizeTextRequest`，从截图文件中提取文本和每个文本片段的 bounding box。

- 输入：截图文件路径
- 输出：`list[{text, bbox}]`，bbox 为 (x, y, w, h) 元组

## Acceptance criteria

- [ ] 从物理截图识别出中文 + 英文文本
- [ ] 每条结果包含 text 字符串和 bounding box 四元组
- [ ] 对微信聊天截图的识别准确率满足使用要求
- [ ] 安全处理空截图（无文本区域）返回空列表

## Blocked by

- [001-project-skeleton-capture](/Users/vwywv/Public/WeChat-QA-Extractor/docs/issues/001-project-skeleton-capture.md)（需要截图文件输入）
