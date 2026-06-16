"""截图与选区 overlay 模块。

提供：
- select_region() -> (x, y, w, h) | None
- capture(x, y, w, h) -> str (临时文件路径)
"""

import sys
from dataclasses import dataclass


@dataclass
class Rect:
    x: int
    y: int
    w: int
    h: int


TEMP_FILE = "/tmp/wechat_qa_temp.png"


class _RegionSelector:
    """全屏半透明 overlay，用户拖拽框选区域。"""

    def __init__(self):
        import tkinter as tk

        self.root = tk.Tk()
        self.root.title("框选消息区域 — 拖拽后松开，Esc 取消")

        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()

        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        self.root.attributes('-alpha', 0.35)
        self.root.configure(bg='black')
        self.root.geometry(f"{screen_w}x{screen_h}+0+0")

        self.canvas = tk.Canvas(
            self.root, bg='black', highlightthickness=0,
            cursor='cross'
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.canvas.create_text(
            screen_w // 2, 40,
            text="拖拽框选微信消息区域，松开确认 | Esc 取消",
            fill='white', font=('', 18)
        )

        self._start_x: int | None = None
        self._start_y: int | None = None
        self._rect_id: int | None = None
        self.selection: Rect | None = None

        self.canvas.bind('<ButtonPress-1>', self._on_press)
        self.canvas.bind('<B1-Motion>', self._on_drag)
        self.canvas.bind('<ButtonRelease-1>', self._on_release)
        self.root.bind('<Escape>', self._on_cancel)
        self.root.bind('<q>', self._on_cancel)
        self.root.after(100, self.root.focus_force)

    def _on_press(self, event):
        self._start_x = event.x
        self._start_y = event.y
        if self._rect_id is not None:
            self.canvas.delete(self._rect_id)
        self._rect_id = self.canvas.create_rectangle(
            self._start_x, self._start_y, self._start_x, self._start_y,
            outline='#00ff88', width=2
        )

    def _on_drag(self, event):
        if self._rect_id is not None and self._start_x is not None:
            self.canvas.coords(
                self._rect_id,
                self._start_x, self._start_y,
                event.x, event.y
            )

    def _on_release(self, event):
        if self._start_x is None or self._start_y is None:
            return
        x1 = min(self._start_x, event.x)
        y1 = min(self._start_y, event.y)
        x2 = max(self._start_x, event.x)
        y2 = max(self._start_y, event.y)
        w = x2 - x1
        h = y2 - y1
        if w < 20 or h < 20:
            return
        self.selection = Rect(x=int(x1), y=int(y1), w=int(w), h=int(h))
        self.root.quit()

    def _on_cancel(self, event=None):
        self.selection = None
        self.root.quit()

    def run(self) -> Rect | None:
        """启动 overlay，阻塞至用户完成选区或取消。"""
        try:
            self.root.mainloop()
            return self.selection
        finally:
            try:
                self.root.destroy()
            except Exception:
                pass


def select_region() -> Rect | None:
    """弹出全屏 overlay 让用户框选区域。返回 Rect 或 None（用户取消）。"""
    selector = _RegionSelector()
    return selector.run()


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


def cleanup_temp():
    """删除临时截图文件（幂等）。"""
    import os
    try:
        os.remove(TEMP_FILE)
    except FileNotFoundError:
        pass
