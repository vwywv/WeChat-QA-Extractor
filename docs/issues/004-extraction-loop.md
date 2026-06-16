---
status: ready-for-agent
labels: [ready-for-agent, afk]
created: 2026-06-16
---

## Parent

[PRD-001](/Users/vwywv/Public/WeChat-QA-Extractor/docs/issues/PRD-001-wechat-qa-extractor.md)

## What to build

实现 `extractor.py` 中的 `extract(region, counterpart_name, stop_keyword, max_records)` 编排循环，以及 `scroller.py` 中的 `CGEventCreateScrollWheelEvent` 滚动模拟。

- 循环体：截图 → OCR → 解析 → 去重合并 → 判断停止条件
- 停止条件：命中关键字 OR 记录数 ≥ max_records
- 硬上限保护：`max_scroll_attempts = max_records * 3`，防止无限循环
- 两次滚动间有固定冷却间隔等待微信重绘
- 正常完成时清理临时文件

## Acceptance criteria

- [ ] `CGEvent` 模拟向上滚动，微信消息区域实际向上翻页
- [ ] 两次滚动间隔实际生效（不可跳过）
- [ ] 记录数达到 threshold 时停止（关键字被设为 None 时）
- [ ] 消息文本命中关键字时停止
- [ ] `max_scroll_attempts` 硬上限不会被突破
- [ ] 完成后 `/tmp/wechat_qa_temp.png` 被删除

## Blocked by

- [003-parser](/Users/vwywv/Public/WeChat-QA-Extractor/docs/issues/003-parser.md)
