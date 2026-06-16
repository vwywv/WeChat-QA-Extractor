"""extractor.py - 抓取任务编排核心（deep module）。

单一入口 extract(region, counterpart_name, stop_keyword, max_records, image_width)，
封装截图 → OCR → 解析 → 滚动的完整循环。
"""

from src.capture import capture_region, cleanup_temp, Rect
from src.ocr import recognize_text
from src.parser import parse_messages, Record
from src.scroller import scroll_up


def extract(
    region: tuple[int, int, int, int],
    counterpart_name: str,
    stop_keyword: str | None,
    max_records: int,
    image_width: int,
) -> list[Record]:
    """执行抓取任务，返回去重后的聊天记录列表。

    Args:
        region: 选区 (x, y, w, h)
        counterpart_name: 对方名称
        stop_keyword: 停止关键字（None 表示不限制）
        max_records: 最大抓取条数
        image_width: 截图区域宽度，用于气泡归属判断

    Returns:
        去重后的 Record 列表

    Raises:
        KeyboardInterrupt: 用户中断时仍会清理临时文件
        RuntimeError: 截图或 OCR 失败时
    """
    x, y, w, h = region
    rect = Rect(x=x, y=y, w=w, h=h)
    max_scroll_attempts = max_records * 3
    all_records: list[Record] = []
    seen_texts: set[str] = set()
    scroll_count = 0

    try:
        while scroll_count < max_scroll_attempts:
            temp_path = capture_region(rect)
            ocr_results = recognize_text(temp_path, image_width=w, image_height=h)
            new_records = parse_messages(ocr_results, counterpart_name, image_width)

            for record in new_records:
                if record.text not in seen_texts:
                    seen_texts.add(record.text)
                    all_records.append(record)

                    if stop_keyword and stop_keyword in record.text:
                        return all_records

                    if len(all_records) >= max_records:
                        return all_records

            scroll_up(x=x + w // 2, y=y + h // 2)
            scroll_count += 1

        return all_records
    finally:
        cleanup_temp()
