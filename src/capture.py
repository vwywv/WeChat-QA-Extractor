"""截图与选区 overlay 模块。

提供：
- select_region() -> Rect | None
- capture_region(rect) -> str (临时文件路径)
- cleanup_temp()

选区通过 AppKit NSWindow 全屏半透明 overlay 实现，用户拖拽绘制矩形。
"""

from dataclasses import dataclass
import os


@dataclass
class Rect:
    x: int
    y: int
    w: int
    h: int


TEMP_FILE = "/tmp/wechat_qa_temp.png"


def _make_selection_view(frame):
    """创建自定义 NSView 子类用于绘制选区矩形。"""
    import AppKit
    import objc

    class SelectionView(AppKit.NSView):
        mouseDownPoint = None
        currentPoint = None
        selection = None

        def mouseDown_(self, event):
            self.mouseDownPoint = event.locationInWindow()
            self.currentPoint = self.mouseDownPoint
            self.setNeedsDisplay_(True)

        def mouseDragged_(self, event):
            self.currentPoint = event.locationInWindow()
            self.setNeedsDisplay_(True)

        def mouseUp_(self, event):
            self.currentPoint = event.locationInWindow()
            if self.mouseDownPoint and self.currentPoint:
                p1 = self.mouseDownPoint
                p2 = self.currentPoint
                x1 = min(p1.x, p2.x)
                y1 = min(p1.y, p2.y)
                w = abs(p2.x - p1.x)
                h = abs(p2.y - p1.y)
                if w >= 20 and h >= 20:
                    screen_h = self.frame().size.height
                    self.selection = {
                        "x": int(x1),
                        "y": int(screen_h - y1 - h),
                        "w": int(w),
                        "h": int(h),
                    }
            self.window().orderOut_(None)
            AppKit.NSApp.stop_(None)

        def drawRect_(self, rect):
            AppKit.NSColor.colorWithWhite_alpha_(0.0, 0.35).set()
            AppKit.NSBezierPath.fillRect_(rect)

            if self.mouseDownPoint and self.currentPoint:
                x1 = min(self.mouseDownPoint.x, self.currentPoint.x)
                y1 = min(self.mouseDownPoint.y, self.currentPoint.y)
                x2 = max(self.mouseDownPoint.x, self.currentPoint.x)
                y2 = max(self.mouseDownPoint.y, self.currentPoint.y)
                sel_rect = AppKit.NSMakeRect(x1, y1, x2 - x1, y2 - y1)
                AppKit.NSColor.clearColor().set()
                AppKit.NSBezierPath.fillRect_(sel_rect)
                AppKit.NSColor.colorWithRed_green_blue_alpha_(0.0, 1.0, 0.53, 1.0).set()
                AppKit.NSBezierPath.strokeRect_(sel_rect)

        def keyDown_(self, event):
            self.window().orderOut_(None)
            AppKit.NSApp.stop_(None)

    view = SelectionView.alloc().initWithFrame_(frame)
    view.setWantsLayer_(True)
    return view


def select_region() -> Rect | None:
    """弹出全屏半透明 overlay 让用户框选区域。返回 Rect 或 None（用户取消）。"""
    import AppKit

    app = AppKit.NSApplication.sharedApplication()

    screen = AppKit.NSMainMenuWindowScreens()[0] if hasattr(AppKit, 'NSMainMenuWindowScreens') else AppKit.NSScreen.mainScreen()
    frame = screen.frame()

    window = AppKit.NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
        frame,
        AppKit.NSWindowStyleMaskBorderless,
        AppKit.NSBackingStoreBuffered,
        False,
    )
    window.setLevel_(AppKit.NSStatusWindowLevel + 1)
    window.setOpaque_(False)
    window.setBackgroundColor_(AppKit.NSColor.clearColor())
    window.setIgnoresMouseEvents_(False)
    window.setAcceptsMouseMovedEvents_(True)

    view = _make_selection_view(frame)
    window.setContentView_(view)
    window.makeKeyAndOrderFront_(None)

    app.run()

    sel = view.selection
    if sel is None:
        return None

    return Rect(x=sel["x"], y=sel["y"], w=sel["w"], h=sel["h"])


def capture_region(rect: Rect) -> str:
    """截取屏幕指定区域并写入临时文件，返回文件路径。"""
    import Quartz
    import Foundation

    region = Quartz.CGRectMake(
        float(rect.x), float(rect.y),
        float(rect.w), float(rect.h)
    )

    image = Quartz.CGWindowListCreateImage(
        region,
        Quartz.kCGWindowListOptionOnScreenOnly,
        0,
        Quartz.kCGWindowImageDefault
    )

    if image is None:
        raise RuntimeError(f"截图失败：区域 {rect}")

    url = Foundation.NSURL.fileURLWithPath_(TEMP_FILE)
    dest = Quartz.CGImageDestinationCreateWithURL(
        url, Quartz.kUTTypePNG, 1, None
    )
    if dest is None:
        raise RuntimeError("无法创建图片目标文件")

    Quartz.CGImageDestinationAddImage(dest, image, None)
    Quartz.CGImageDestinationFinalize(dest)

    return TEMP_FILE


def cleanup_temp() -> None:
    """删除临时截图文件（幂等）。"""
    try:
        os.remove(TEMP_FILE)
    except FileNotFoundError:
        pass
