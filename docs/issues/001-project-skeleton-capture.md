---
status: ready-for-agent
labels: [ready-for-agent, afk]
created: 2026-06-16
---

## Parent

[PRD-001](/Users/vwywv/Public/WeChat-QA-Extractor/docs/issues/PRD-001-wechat-qa-extractor.md)

## What to build

搭建 `src/` 目录结构，实现 Tkinter 全屏半透明 overlay 用于框选微信消息区域，并用 CoreGraphics 截取指定区域写入 `/tmp/wechat_qa_temp.png`。

- 用户运行后看到全屏半透明窗口，鼠标拖拽绘制选区矩形
- 释放鼠标后记录选区屏幕坐标，关闭 overlay
- 将选区截图写入固定临时文件路径

## Acceptance criteria

- [ ] `src/` 目录结构就位（capture.py, ocr.py, scroller.py, parser.py, extractor.py, cli.py 空文件）
- [ ] Tkinter overlay 可拖拽绘制矩形选区，释放鼠标返回 (x, y, w, h)
- [ ] 截图成功写入 `/tmp/wechat_qa_temp.png`
- [ ] 用户按 Esc 或关闭 overlay 窗口可取消选区
- [ ] 选区坐标不超出屏幕分辨率边界

## Blocked by

None — 可以立即开始。
