---
status: ready-for-agent
labels: [ready-for-agent, afk]
created: 2026-06-16
---

## Parent

[PRD-001](/Users/vwywv/Public/WeChat-QA-Extractor/docs/issues/PRD-001-wechat-qa-extractor.md)

## What to build

为核心模块编写系统安全边界测试，mock 所有系统调用。

- `extractor`：临时文件在正常退出、Ctrl+C、异常崩溃三种路径下均被删除；滚动硬上限不被突破；`KeyboardInterrupt` 不残留 Tkinter 窗口
- `scroller`：滚动坐标合法性校验；冷却间隔验证
- `capture`：选区 overlay 所有退出路径关闭；截图区域不超屏幕
- `parser`：气泡分组 / 去重 / 空输入边界（纯单元测试）

## Acceptance criteria

- [ ] extractor 测试覆盖正常退出、KeyboardInterrupt、异常三条路径的临时文件清理
- [ ] extractor 测试滚动硬上限不被突破
- [ ] scroller 测试坐标合法性和冷却间隔
- [ ] capture 测试 overlay 关闭和边界
- [ ] parser 单元测试覆盖：分组 / 去重 / 空输入 / 全重复
- [ ] `python -m pytest` 全部通过

## Blocked by

- [004-extraction-loop](/Users/vwywv/Public/WeChat-QA-Extractor/docs/issues/004-extraction-loop.md)
