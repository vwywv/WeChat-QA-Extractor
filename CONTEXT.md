# WeChat-QA-Extractor

从微信 Mac 版聊天窗口中通过截图+OCR 提取一对一私聊记录，输出为标准 QA 格式，为后续喂给大语言模型做准备。

## Language

**抓取任务**：
一次完整的程序运行，包括选区标定、参数输入、滚动抓取、去重合并、格式化输出。
_Avoid_: session, run, extraction session

**消息区域**：
微信聊天窗口中包含聊天气泡的视觉区域，不含标题栏、联系人信息栏、输入框。
_Avoid_: 聊天区域, chat area, content pane

**选区**：
用户通过 AppKit NSWindow 全屏半透明 overlay 在屏幕上拖拽绘制的矩形框，标记消息区域的屏幕坐标。
_Avoid_: 框选, crop zone, ROI

**气泡**：
一条消息在微信界面中的视觉呈现单元。按颜色区分：绿色气泡 = 我，白色/灰色气泡 = 对方。
_Avoid_: 消息单元, message item, chat bubble

**对方名称**：
每次抓取任务启动时由用户手动输入，用于输出格式中标识对方消息。一对一私聊场景有效。
_Avoid_: counterparty, peer, contact name

**停止条件**：
控制抓取终止的逻辑，支持双模判定——按关键字命中或按记录条数达标。两者在启动时交互输入，需双重确认。
_Avoid_: 截止条件, boundary, termination rule

**记录**：
去重后的一条完整消息，包含发言角色和文本内容。输出单位。
_Avoid_: entry, row, line
