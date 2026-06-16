#!/usr/bin/env python3
"""探测微信 Mac 版的 Accessibility 树，确认消息内容是否可读。"""

import Quartz
from HIServices import (
    AXUIElementCreateApplication,
    AXUIElementCopyAttributeValue,
    kAXRoleAttribute,
    kAXSubroleAttribute,
    kAXTitleAttribute,
    kAXDescriptionAttribute,
    kAXValueAttribute,
    kAXChildrenAttribute,
    kAXFocusedWindowAttribute,
    kAXWindowsAttribute,
)

def ax_get(el, attr):
    """安全读取 AX 属性，返回 Python 对象或 None"""
    err, value = AXUIElementCopyAttributeValue(el, attr, None)
    if err == 0:
        return value
    return None

def get_element_info(el):
    """提取一个 AX 元素的关键信息"""
    info = {}
    role = ax_get(el, kAXRoleAttribute)
    if role:
        info['role'] = str(role)
    subrole = ax_get(el, kAXSubroleAttribute)
    if subrole:
        info['subrole'] = str(subrole)
    title = ax_get(el, kAXTitleAttribute)
    if title:
        info['title'] = str(title)[:120]
    desc = ax_get(el, kAXDescriptionAttribute)
    if desc:
        info['desc'] = str(desc)[:120]
    value = ax_get(el, kAXValueAttribute)
    if value:
        info['value'] = str(value)[:120]
    children = ax_get(el, kAXChildrenAttribute)
    if children:
        info['child_count'] = len(children)
    return info

def get_children(el):
    """获取子元素列表"""
    children = ax_get(el, kAXChildrenAttribute)
    if children:
        return list(children)
    return []

def dump_tree(el, indent=0, max_depth=8):
    """递归 dump AX 树"""
    if indent > max_depth:
        return

    info = get_element_info(el)
    prefix = "  " * indent

    role = info.get('role', '???')
    title = info.get('title', '')
    desc = info.get('desc', '')
    value = info.get('value', '')
    child_count = info.get('child_count', 0)

    extras = []
    if title:
        extras.append(f"title='{title}'")
    if desc:
        extras.append(f"desc='{desc}'")
    if value:
        extras.append(f"value='{value}'")

    line = f"{prefix}[{role}]"
    if extras:
        line += " " + " ".join(extras)
    if child_count:
        line += f" ({child_count} children)"

    print(line)

    # 标记疑似目标
    if role in ('AXList', 'AXTable', 'AXScrollArea', 'AXCell', 'AXStaticText', 'AXGroup'):
        combined = (title + desc + value).lower()
        if any(kw in combined for kw in ('消息', 'message', '聊天', 'chat')):
            print(f"{prefix}  ⬅ ⭐ 疑似消息区域！")

    # 递归子节点
    for i, child in enumerate(get_children(el)):
        if i < 50:
            dump_tree(child, indent + 1, max_depth)

def main():
    apps = Quartz.NSWorkspace.sharedWorkspace().runningApplications()
    wechat_app = None
    for app in apps:
        if app.bundleIdentifier() == 'com.tencent.xinWeChat':
            wechat_app = app
            break

    if not wechat_app:
        print("❌ 未检测到微信在运行，请先打开微信")
        return

    pid = wechat_app.processIdentifier()
    print(f"✅ 找到微信进程 (PID: {pid})")
    print(f"   App Name: {wechat_app.localizedName()}")

    ax_app = AXUIElementCreateApplication(pid)

    # 获取焦点窗口
    focused_window = ax_get(ax_app, kAXFocusedWindowAttribute)

    if focused_window:
        print("\n📌 当前焦点窗口的 AX 树 (深度 ≤ 8):")
        print("=" * 60)
        dump_tree(focused_window)
    else:
        print("\n⚠️ 未获取到焦点窗口，尝试枚举所有窗口...")
        windows = ax_get(ax_app, kAXWindowsAttribute)
        if windows:
            print(f"找到 {len(windows)} 个窗口")
            for i, win in enumerate(list(windows)[:3]):
                info = get_element_info(win)
                t = info.get('title', '???')
                print(f"\n--- 窗口 {i+1}: {t[:60]} ---")
                dump_tree(win, max_depth=5)

    print("\n" + "=" * 60)
    print("🔍 探测完成。请把上面输出的内容发给我。")

if __name__ == '__main__':
    main()
