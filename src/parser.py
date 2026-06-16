"""parser.py - OCR 结果解析为聊天记录。

将 OCR 返回的 [{text, bbox}] 列表解析为 Record 列表：
- 按 bbox x 坐标区分气泡归属（左=我，右=对方）
- 过滤时间戳、撤回提示、系统消息
- strip() 精确文本去重
"""

import re
from dataclasses import dataclass


@dataclass
class Record:
    role: str
    text: str


_TIMESTAMP_RE = re.compile(
    r"^(上午|下午|凌晨|早上|晚上|中午)\s*\d{1,2}:\d{2}"  # 上午 10:32
    r"|^(昨天|前天|今天)\s*(上午|下午|凌晨|早上|晚上|中午)?\s*\d{1,2}:\d{2}"  # 昨天 下午 3:00
    r"|^(星期[一二三四五六日天]|周一|周二|周三|周四|周五|周六|周日)\s*(上午|下午)?\s*\d{1,2}:\d{2}"  # 周三 下午 2:00
    r"|^\d{4}[/\-]\d{1,2}[/\-]\d{1,2}"  # 2026/06/16
    r"|^\d{1,2}[/\-]\d{1,2}[/\-]\d{1,2}"  # 6/16/26
)

_SYSTEM_PATTERNS = [
    "撤回了一条消息",
    "以下是新消息",
    "你已添加了",
    "以上是打招呼的内容",
]


def _is_noise(text: str) -> bool:
    """判断文本是否为非对话内容（时间戳、系统消息等）。"""
    stripped = text.strip()
    if not stripped:
        return True
    if _TIMESTAMP_RE.match(stripped):
        return True
    for pat in _SYSTEM_PATTERNS:
        if pat in stripped:
            return True
    return False


def parse_messages(
    ocr_results: list[dict],
    counterpart_name: str,
    screen_width: int,
) -> list[Record]:
    """将 OCR 结果解析为聊天记录列表。

    Args:
        ocr_results: OCR 返回的 [{text, bbox}] 列表，bbox 为 (x, y, w, h)
        counterpart_name: 对方名称
        screen_width: 屏幕宽度，用于判断左右气泡归属

    Returns:
        去重后的 Record 列表
    """
    if not ocr_results:
        return []

    mid_x = screen_width / 2
    seen_texts: set[str] = set()
    records: list[Record] = []

    for item in ocr_results:
        text = item["text"]
        stripped = text.strip()

        if _is_noise(stripped):
            continue

        if stripped in seen_texts:
            continue

        x = item["bbox"][0]
        role = "我" if x < mid_x else counterpart_name

        seen_texts.add(stripped)
        records.append(Record(role=role, text=stripped))

    return records
