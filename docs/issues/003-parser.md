---
status: ready-for-agent
labels: [ready-for-agent, afk]
created: 2026-06-16
---

## Parent

[PRD-001](/Users/vwywv/Public/WeChat-QA-Extractor/docs/issues/PRD-001-wechat-qa-extractor.md)

## What to build

将 OCR 返回的 `[{text, bbox}]` 列表解析为聊天记录列表。

- 按 bbox x 坐标区分左右气泡归属：左侧/绿色气泡 → `[我]`，右侧/白灰气泡 → `[对方名称]`（用户启动时输入）
- 过滤疑似时间戳、撤回提示、系统消息等非对话文本行
- 对已收集记录做 `strip()` 精确文本去重，跳过完全重复的消息
- 输出统一的 Record 结构

## Acceptance criteria

- [ ] 同 x 坐标范围的消息归为同一发言人，不同 x 坐标正确分离
- [ ] 时间戳行（如 "上午 10:32"）被过滤
- [ ] 撤回/系统提示行被过滤
- [ ] 完全相同的文本（strip 后）被去重，仅保留首次出现
- [ ] 相似但不同的文本（如 "好的" 和 "好的👌"）均保留
- [ ] 空 OCR 输入返回空列表

## Blocked by

- [002-vision-ocr](/Users/vwywv/Public/WeChat-QA-Extractor/docs/issues/002-vision-ocr.md)
