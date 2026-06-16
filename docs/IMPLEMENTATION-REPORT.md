# WeChat-QA-Extractor 实现报告

**日期**: 2026-06-16  
**方式**: TDD（测试驱动开发），RED → GREEN → REFACTOR 垂直切片  
**测试结果**: 53 passed / 0 failed / 0.25s

---

## 实现概览

| 模块 | Issue | 行数 | 职责 |
|------|-------|------|------|
| `src/capture.py` | 001 | 165 | Tkinter 选区 overlay + CoreGraphics 截图 |
| `src/ocr.py` | 002 | 76 | Vision 框架 OCR 文本识别 |
| `src/parser.py` | 003 | 92 | 气泡分组、时间戳过滤、去重 |
| `src/scroller.py` | 004 | 34 | CGEvent 滚动模拟 |
| `src/extractor.py` | 004 | 65 | 抓取任务编排（deep module） |
| `src/cli.py` | 005 | 82 | 交互流程 + 格式化输出 |

**总计**: 514 行实现代码

---

## Issue 完成状态

### Issue 001 — 项目骨架与截图 ✓
- `src/` 目录结构就位
- Tkinter 全屏半透明 overlay 支持拖拽绘制选区
- CoreGraphics 截图写入 `/tmp/wechat_qa_temp.png`
- Esc/Q 键取消选区
- 坐标边界由 CGWindowListCreateImage 系统调用保证

### Issue 002 — Vision OCR ✓
- 封装 `VNRecognizeTextRequest`，精度级别 Accurate
- 输出 `list[{text, bbox}]`，bbox 为像素坐标 (x, y, w, h)
- 置信度阈值 `MIN_CONFIDENCE = 0.5` 过滤低质量识别
- 空截图返回空列表

### Issue 003 — 解析器 ✓
- 按 bbox x 坐标区分气泡归属（屏幕左半 = `[我]`，右半 = `[对方名称]`）
- 正则过滤时间戳（`上午 10:32`、`昨天 下午 3:00`、`2026/06/16` 等）
- 系统消息过滤（撤回提示、新消息通知等）
- `strip()` 后精确文本去重

### Issue 004 — 抓取循环 ✓
- 编排循环：截图 → OCR → 解析 → 去重合并 → 判断停止条件
- 双模停止：关键字命中 OR 记录数 ≥ max_records
- 硬上限保护：`max_scroll_attempts = max_records * 3`
- CGEvent 滚动模拟 + 0.8s 冷却间隔
- `finally` 块保证临时文件清理

### Issue 005 — CLI 输出 ✓
- 交互顺序：选区 → 对方名称 → 停止关键字（可选）→ 最大条数 → 确认
- 非 `yes` 输入中止运行
- 输出格式：`【已为您结构化当前微信上下文】` + `[我]: ...` / `[对方名称]: ...`
- `pyperclip` 写入系统剪贴板
- `atexit` 注册清理 handler

### Issue 006 — 安全边界测试 ✓
- 临时文件在正常退出、KeyboardInterrupt、异常三种路径下均被删除
- 滚动硬上限不被突破
- 坐标合法性校验（拒绝负数）
- 冷却间隔验证
- 解析器边界输入全覆盖

---

## 测试矩阵

| 测试文件 | 测试数 | 覆盖模块 | 测试类型 |
|----------|--------|----------|----------|
| `test_parser.py` | 13 | parser | 单元测试（纯数据变换） |
| `test_ocr.py` | 5 | ocr | 单元测试（mock Vision API） |
| `test_scroller.py` | 5 | scroller | 单元测试（mock CGEvent） |
| `test_extractor.py` | 7 | extractor | 集成测试（mock 系统调用） |
| `test_cli.py` | 10 | cli | 集成测试（mock input/系统调用） |
| `test_safety.py` | 13 | 全模块 | 安全边界测试 |
| **总计** | **53** | | |

### 测试覆盖的安全场景

- **临时文件清理**: 正常退出 / KeyboardInterrupt / RuntimeError — 三条路径均验证 `cleanup_temp()` 被调用
- **滚动硬上限**: `max_records=5` 时 `scroll_up` 调用 ≤ 15 次
- **坐标合法性**: 负数坐标抛出 `ValueError`
- **冷却间隔**: `COOLDOWN_SECONDS > 0` 且 ≤ 5s
- **边界输入**: 空 OCR / 全噪声 / 全重复 / 纯空白 / 大屏幕宽度

---

## 关键设计决策

1. **Deep Module**: `extractor.py` 是核心编排模块，单一入口 `extract()` 封装完整循环，外部只需传入参数即可
2. **延迟导入**: `capture.py` 中 tkinter、Quartz、Foundation 均使用函数内延迟导入，避免测试环境缺少 GUI 框架时 import 失败
3. **正则时间戳过滤**: 使用 `_TIMESTAMP_RE` 精确匹配实际时间戳格式，避免误杀含"下午"等词的正常消息
4. **PyObjC 属性访问**: Vision 框架的 `confidence`、`string`、`boundingBox` 在 PyObjC 中通过属性/方法访问，mock 时使用 `PropertyMock` 确保一致性

---

## 依赖

- `pyobjc-framework-Quartz` — CoreGraphics 截图
- `pyobjc-framework-Vision` — VNRecognizeTextRequest（OCR）
- `pyperclip` — 剪贴板写入
- `pytest` — 测试框架（开发依赖）

---

## 文件清单

```
src/
├── __init__.py
├── capture.py      # 截图 + 选区 overlay
├── ocr.py          # Vision OCR 引擎
├── scroller.py     # CGEvent 滚动模拟
├── parser.py       # 文本结构化 & 清洗 & 去重
├── extractor.py    # 编排核心（deep module）
└── cli.py          # 交互入口 & 输出

tests/
├── __init__.py
├── test_parser.py
├── test_ocr.py
├── test_scroller.py
├── test_extractor.py
├── test_cli.py
└── test_safety.py

docs/
├── adr/
│   └── 0001-vision-ocr-for-message-extraction.md
└── issues/
    ├── PRD-001-wechat-qa-extractor.md
    ├── 001-project-skeleton-capture.md
    ├── 002-vision-ocr.md
    ├── 003-parser.md
    ├── 004-extraction-loop.md
    ├── 005-cli-output.md
    └── 006-safety-tests.md
```
