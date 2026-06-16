#!/usr/bin/env python3
"""深度扫描微信所有窗口的 AX 树"""

import Quartz
from HIServices import (
    AXUIElementCreateApplication,
    AXUIElementCopyAttributeValue,
    kAXRoleAttribute,
    kAXTitleAttribute,
    kAXDescriptionAttribute,
    kAXValueAttribute,
    kAXChildrenAttribute,
    kAXWindowsAttribute,
    kAXFocusedWindowAttribute,
)

def ax_get(el, attr):
    err, value = AXUIElementCopyAttributeValue(el, attr, None)
    if err == 0:
        return value
    return None

def dump_all(el, max_depth=10):
    """深度 dump，打印每层的 role 和关键文本"""
    def _dump(e, depth=0):
        if depth > max_depth:
            return
        role = ax_get(e, kAXRoleAttribute)
        title = ax_get(e, kAXTitleAttribute)
        desc = ax_get(e, kAXDescriptionAttribute)
        value = ax_get(e, kAXValueAttribute)
        children = ax_get(e, kAXChildrenAttribute)

        role_s = str(role) if role else '?'
        extras = []
        if title:
            extras.append(f"title='{str(title)[:80]}'")
        if desc:
            extras.append(f"desc='{str(desc)[:80]}'")
        if value:
            extras.append(f"value='{str(value)[:80]}'")

        line = "  " * depth + f"[{role_s}]"
        if extras:
            line += " " + " ".join(extras)
        if children:
            line += f" ({len(children)} children)"
        print(line)

        if children:
            for child in list(children)[:100]:
                _dump(child, depth + 1)

    _dump(el)

def main():
    apps = Quartz.NSWorkspace.sharedWorkspace().runningApplications()
    wechat_app = None
    for app in apps:
        if app.bundleIdentifier() == 'com.tencent.xinWeChat':
            wechat_app = app
            break

    if not wechat_app:
        print("❌ 未检测到微信在运行")
        return

    pid = wechat_app.processIdentifier()
    ax_app = AXUIElementCreateApplication(pid)

    # 枚举所有窗口
    windows = ax_get(ax_app, kAXWindowsAttribute)
    if windows:
        wins = list(windows)
        print(f"🔍 微信共有 {len(wins)} 个窗口\n")
        for i, win in enumerate(wins):
            title = ax_get(win, kAXTitleAttribute)
            role = ax_get(win, kAXRoleAttribute)
            children = ax_get(win, kAXChildrenAttribute)
            child_count = len(children) if children else 0
            print(f"{'='*60}")
            print(f"窗口 {i+1}: role={role}, title='{title}', {child_count} 个直接子节点")
            print(f"{'='*60}")
            dump_all(win)
            print()
    else:
        # 尝试焦点窗口
        fw = ax_get(ax_app, kAXFocusedWindowAttribute)
        if fw:
            print("📌 焦点窗口:")
            dump_all(fw)
        else:
            print("❌ 未获取到任何窗口")

    print("🔍 深度扫描完成")

if __name__ == '__main__':
    main()
