---
status: ready-for-agent
labels: [ready-for-agent]
created: 2026-06-16
---

## Problem Statement

微信 Mac 版聊天窗口中无法 Ctrl+A 全选历史消息，导致将对话上下文提取为结构化文本的流程非常低效——用户需要手动逐条复制、手动标注发言角色、手动整理格式。在需要将对话喂给大语言模型的场景下，这个手动过程耗时且容易出错。本工具通过系统级截图 + OCR 实现免复制、免注入、完全走系统原生接口的聊天记录结构化抓取。

## Solution

一个 macOS 桌面 CLI 工具，每次运行时：

1. 用户通过 AppKit NSWindow 全屏半透明 overlay 框选微信消息区域的屏幕坐标
2. 用户输入对方名称、可选的停止关键字、最大抓取条数（双重确认）
3. 程序从用户所在位置开始，循环：截图 → Vision OCR 识别文本 → 按气泡左右颜色区分 `[我]`/`[对方名称]` → 向上滚动 → 去重合并
4. 到达停止条件后，格式化输出为 QA 对话文本并写入系统剪贴板
5. 所有临时文件和系统资源在退出时清理

## User Stories

1. 作为一个想喂对话给 LLM 的用户，我希望一键框选聊天区域后程序自动抓取聊天记录，无需手动逐条复制粘贴
2. 作为注重隐私的用户，我希望程序只调用系统原生 Accessibility / OCR 接口，不注入微信进程、不读本地文件
3. 作为需要灵活边界的用户，我可以通过输入关键字（如"那先这样"）来指定抓取截止位置
4. 作为需要控制输出量的用户，我可以设置最大抓取条数来限制输出规模
5. 作为回顾历史对话的用户，我可以手动滚动到任意历史位置作为抓取起点
6. 作为需要即时使用的用户，我期望结果直接进入系统剪贴板，Ctrl+V 即可粘贴
7. 作为在意系统安全的用户，我期望即使在程序异常退出时，也不留下未清理的临时文件或系统资源
8. 作为一对一私聊场景的用户，我期望输出中明确区分 `[我]` 和 `[对方名称]`
9. 作为需要精确截断的用户，我期望看到的记录是去重后的，不会因为滚动重叠而产生重复消息
10. 作为日常使用者，我期望启动流程简洁：输入对方名称 → 停关键词（可选跳过）→ 条数 → 确认 → 开始

## Implementation Decisions

### 核心技术路线：Vision OCR

微信 Mac 版使用自绘渲染，其窗口的 Accessibility (AX) 树中仅包含标题栏按钮，聊天消息内容完全不暴露给 Accessibility API（已通过探测脚本 `probe_wechat_ax.py` 验证）。因此采用 **CoreGraphics 截图 + Vision 框架 OCR** 方案。详见 ADR-0001。

### 平台支持

- **macOS**：本次完整实现
- **Windows**：预留 `ChatReader` 接口，待后续使用 `uiautomation` 实现

### 气泡归属判定

通过 Vision OCR 返回的 bounding box x 坐标区分消息发送方：
- 坐标偏左且气泡为绿色（微信默认） → `[我]`
- 坐标偏右且气泡为白/灰色 → `[对方名称]`

对方名称由用户在每次运行启动时手动输入。

### 模块架构

```
src/
├── capture.py    # 截图 + 选区 overlay
├── ocr.py        # Vision OCR 引擎
├── scroller.py   # CGEvent 滚动模拟
├── parser.py     # 文本结构化 & 清洗 & 去重
├── extractor.py  # 编排核心（deep module）
└── cli.py        # 交互入口 & 输出
```

**Deep module** 是 `extractor`：单一入口 `extract(region, counterpart_name, stop_keyword, max_records) -> list[Record]`，封装截图→OCR→解析→滚动的完整循环。

### 截图策略

使用 `CGWindowListCreateImage`（或 `screencapture -R`）将截图写入 `/tmp/wechat_qa_temp.png`，每次运行复写同一个文件，退出时通过 `atexit` + `finally` 双重保障删除。

### 滚动策略

使用 `CGEventCreateScrollWheelEvent` + `CGEventPost(kCGHIDEventTap, ...)` 模拟向上滚动。两次滚动间有固定冷却间隔等待微信渲染。滚动循环有硬上限保护：`max_scroll_attempts = max_records * 3`。

### 停止条件（双模判定）

两种模式独立可配置，任一触发即停止：

- **按条数**：去重后的记录总数 ≥ `MAX_RECORDS`
- **按关键字**：某条消息文本包含 `STOP_KEYWORD`

### 交互流程

1. 提示用户框选消息区域（AppKit NSWindow overlay）
2. 依次输入：对方名称 → 停止关键字（回车跳过）→ 最大条数
3. 展示运行参数，要求用户键入 `yes` 双重确认
4. 开始抓取，滚动循环
5. 完成 → 格式化 → 写入剪贴板 → 清理 → 退出

### 去重策略

对每条 OCR 提取的消息做 `strip()` 后，在已收集记录列表中精确文本匹配，完全相同的跳过。

### 输出格式

```
【已为您结构化当前微信上下文】

[我]: 下午的会你参加吗？
[张三]: 参加，几点开始？
[我]: 两点，在三楼会议室。
```

输出通过 `pyperclip` 写入系统剪贴板。

### 依赖库

- `pyobjc-framework-Cocoa` — AppKit overlay + Foundation
- `pyobjc-framework-Quartz` — CoreGraphics 截图
- `pyobjc-framework-Vision` — VNRecognizeTextRequest（OCR）
- `pyperclip` — 剪贴板写入

## Testing Decisions

### 测试原则

只测试外部行为和系统安全边界，不测试实现细节。mock 所有系统调用。

### 必测模块

1. **`extractor` — 编排核心**
   - 测试临时文件在正常退出、Ctrl+C、异常崩溃三种路径下均被删除
   - 测试滚动循环硬上限不被突破
   - 测试 `KeyboardInterrupt` 不残留 overlay 窗口或 CGEvent

2. **`scroller` — 滚动**
   - 测试坐标合法性（不滚出屏幕边界）
   - 测试两次滚动间冷却间隔实际存在

3. **`capture` — 截图与选区**
   - 测试选区 overlay 在所有退出路径下关闭
   - 测试截图区域不超出屏幕分辨率边界

### 建议测模块

4. **`parser` — 纯数据变换（单元测试）**
   - 同 x 坐标消息合并，不同 x 坐标分离
   - 完全重复文本被去重，相近但不同的文本保留
   - 空输入 / 单条 / 全重复输入边界

## Out of Scope

- 群聊多发言人识别（只做一对一私聊）
- OCR 结果的高精度语义清洗（先粗粒度，后续迭代）
- 非简体中文/英文的聊天内容
- Windows 平台实现（预留接口但非本次开发范围）
- GUI 界面（纯 CLI + 选区 overlay）
- 配置文件持久化（每次运行手动输入参数）

## Further Notes

- 探测脚本 `probe_wechat_ax.py` 和 `probe_wechat_ax2.py` 保留在项目根目录，记录 AX 方案不可行的验证过程
- `CONTEXT.md` 为领域术语表，`docs/adr/0001-*.md` 为核心技术决策记录
- 对方名称区分大小写，停止关键字匹配区分大小写
- 角色标签统一为 `[我]` 和 `[对方名称]`，不掺杂个人情感判断
