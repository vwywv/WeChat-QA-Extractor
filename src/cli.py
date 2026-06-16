"""cli.py - 交互入口与输出格式化。

启动交互流程：选区 → 对方名称 → 停止关键字 → 最大条数 → 确认 → 抓取 → 输出。
"""

import sys
import atexit
import pyperclip

from src.capture import select_region, cleanup_temp
from src.extractor import extract
from src.parser import Record


def format_records(records: list[Record], counterpart_name: str) -> str:
    """将记录列表格式化为 QA 对话文本。"""
    if not records:
        return ""

    header = "【已为您结构化当前微信上下文】"
    lines = [header]
    for r in records:
        lines.append(f"[{r.role}]: {r.text}")
    return "\n".join(lines)


def run() -> None:
    """主入口：交互流程 + 抓取 + 输出。"""
    atexit.register(cleanup_temp)

    print("请在弹出的半透明窗口中拖拽框选微信消息区域...")
    region = select_region()
    if region is None:
        print("已取消。")
        sys.exit(1)

    counterpart_name = input("请输入对方名称: ").strip()
    if not counterpart_name:
        print("对方名称不能为空。")
        sys.exit(1)

    keyword_input = input("请输入停止关键字（回车跳过）: ").strip()
    stop_keyword = keyword_input if keyword_input else None

    max_records_str = input("请输入最大抓取条数: ").strip()
    try:
        max_records = int(max_records_str)
    except ValueError:
        print("请输入有效的数字。")
        sys.exit(1)

    print(f"\n运行参数：")
    print(f"  选区: ({region.x}, {region.y}, {region.w}, {region.h})")
    print(f"  对方名称: {counterpart_name}")
    print(f"  停止关键字: {stop_keyword or '无'}")
    print(f"  最大条数: {max_records}")

    confirm = input("\n确认开始抓取？(yes/no): ").strip().lower()
    if confirm != "yes":
        print("已取消。")
        sys.exit(0)

    print("开始抓取...")

    records = extract(
        region=(region.x, region.y, region.w, region.h),
        counterpart_name=counterpart_name,
        stop_keyword=stop_keyword,
        max_records=max_records,
        screen_width=region.w,
    )

    output = format_records(records, counterpart_name)
    if output:
        pyperclip.copy(output)
        print(f"\n{output}")
        print(f"\n已抓取 {len(records)} 条记录，结果已写入剪贴板。")
    else:
        print("未抓取到任何记录。")
