# 使用 Vision OCR 而非 Accessibility API 提取聊天消息

微信 Mac 版使用自绘渲染，其窗口的 AX 树仅包含标题栏按钮，聊天消息内容完全不可访问。因此放弃基于 AX 的方案，改用 CoreGraphics 截图 + Vision 框架 OCR 提取消息文本。

**Considered Options**

- **uiautomation / Accessibility API**：实测微信 Mac 版 AX 树为空，无法获取消息内容。Windows 版可行，留接口待后续。
- **本地数据库读取**：可能涉及逆向加密格式，与安全规范（免注入、走可访问性接口）冲突，排除。
- **Vision OCR**：苹果原生框架，中英文识别精度高，零注入风险，选此方案。

**截图传递方式**

- **内存传递**：将 CGImage 直接喂入 VNImageRequestHandler，无文件残留。
- **暂存文件**：CGImageDestinationCreateWithURL 写入 `/tmp/wechat_qa_temp.png`，OCR 完成后删除。选择此方案，因为调试时可检查中间截图，且 `atexit` + `finally` 双重保障确保退出时清理。
