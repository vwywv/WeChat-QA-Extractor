---
status: ready-for-agent
labels: [ready-for-agent, afk]
created: 2026-06-16
---

## Parent

[PRD-001](/Users/vwywv/Public/WeChat-QA-Extractor/docs/issues/PRD-001-wechat-qa-extractor.md)

## What to build

实现 CLI 启动交互流程和输出格式化。

- 启动后依次提示：框选消息区域 → 输入对方名称 → 输入停止关键字（回车跳过）→ 输入最大条数 → 展示运行参数 → 要求键入 `yes` 确认
- 调用 `extract()` 获取记录列表
- 格式化为标准 QA 文本：`[我]: ...` / `[对方名称]: ...`
- 通过 `pyperclip` 写入系统剪贴板
- `atexit` 注册清理 handler

## Acceptance criteria

- [ ] 交互顺序正确：选区 → 对方名称 → 关键字（可选）→ 条数 → 确认
- [ ] 用户输入非 yes 时中止运行
- [ ] 输出格式为 `[我]: 消息内容` 和 `[对方名称]: 消息内容`
- [ ] 结果成功写入系统剪贴板，Ctrl+V 可粘贴
- [ ] `atexit` handler 在任何退出路径下删除临时文件

## Blocked by

- [004-extraction-loop](/Users/vwywv/Public/WeChat-QA-Extractor/docs/issues/004-extraction-loop.md)
