"""scroller.py - CGEvent 滚动模拟。

使用 CGEventCreateScrollWheelEvent 模拟向上滚动。
两次滚动间有固定冷却间隔等待微信重绘。
"""

import time
import Quartz

COOLDOWN_SECONDS = 0.8
DEFAULT_SCROLL_AMOUNT = 3


def scroll_up(x: int, y: int, amount: int = DEFAULT_SCROLL_AMOUNT) -> None:
    """在指定坐标模拟向上滚动。

    Args:
        x: 鼠标 x 坐标
        y: 鼠标 y 坐标
        amount: 滚动量（行数）

    Raises:
        ValueError: 坐标为负数时
    """
    if x < 0 or y < 0:
        raise ValueError(f"坐标不能为负数: ({x}, {y})")

    event = Quartz.CGEventCreateScrollWheelEvent(
        None,  # source
        Quartz.kCGScrollEventUnitLine,
        1,  # wheelCount
        amount,  # wheel1 (positive = up)
    )
    Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)
    time.sleep(COOLDOWN_SECONDS)
