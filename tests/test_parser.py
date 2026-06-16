import pytest
from src.parser import Record, parse_messages


class TestRecordStructure:
    def test_record_has_role_and_text(self):
        r = Record(role="我", text="你好")
        assert r.role == "我"
        assert r.text == "你好"


class TestBubbleGrouping:
    def test_left_bubble_is_me(self):
        ocr = [{"text": "你好", "bbox": (50, 100, 80, 30)}]
        records = parse_messages(ocr, counterpart_name="张三", screen_width=400)
        assert len(records) == 1
        assert records[0].role == "我"

    def test_right_bubble_is_counterpart(self):
        ocr = [{"text": "好的", "bbox": (250, 100, 80, 30)}]
        records = parse_messages(ocr, counterpart_name="张三", screen_width=400)
        assert len(records) == 1
        assert records[0].role == "张三"

    def test_mixed_bubbles_correct_roles(self):
        ocr = [
            {"text": "下午开会吗", "bbox": (50, 100, 100, 30)},
            {"text": "开，几点", "bbox": (250, 150, 80, 30)},
            {"text": "两点", "bbox": (50, 200, 50, 30)},
        ]
        records = parse_messages(ocr, counterpart_name="李四", screen_width=400)
        assert len(records) == 3
        assert records[0].role == "我"
        assert records[1].role == "李四"
        assert records[2].role == "我"


class TestFiltering:
    def test_filter_timestamp(self):
        ocr = [
            {"text": "上午 10:32", "bbox": (180, 50, 60, 20)},
            {"text": "你好", "bbox": (50, 100, 50, 30)},
        ]
        records = parse_messages(ocr, counterpart_name="张三", screen_width=400)
        assert len(records) == 1
        assert records[0].text == "你好"

    def test_filter_withdraw_message(self):
        ocr = [
            {"text": "你撤回了一条消息", "bbox": (150, 50, 120, 20)},
            {"text": "好的", "bbox": (250, 100, 50, 30)},
        ]
        records = parse_messages(ocr, counterpart_name="张三", screen_width=400)
        assert len(records) == 1
        assert records[0].text == "好的"

    def test_filter_system_notification(self):
        ocr = [
            {"text": "以下是新消息", "bbox": (150, 50, 100, 20)},
            {"text": "收到", "bbox": (50, 100, 50, 30)},
        ]
        records = parse_messages(ocr, counterpart_name="张三", screen_width=400)
        assert len(records) == 1
        assert records[0].text == "收到"


class TestDeduplication:
    def test_exact_duplicate_removed(self):
        ocr = [
            {"text": "好的", "bbox": (50, 100, 50, 30)},
            {"text": "好的", "bbox": (50, 100, 50, 30)},
        ]
        records = parse_messages(ocr, counterpart_name="张三", screen_width=400)
        assert len(records) == 1

    def test_similar_but_different_kept(self):
        ocr = [
            {"text": "好的", "bbox": (50, 100, 50, 30)},
            {"text": "好的👌", "bbox": (50, 150, 60, 30)},
        ]
        records = parse_messages(ocr, counterpart_name="张三", screen_width=400)
        assert len(records) == 2

    def test_duplicate_after_strip(self):
        ocr = [
            {"text": "  好的  ", "bbox": (50, 100, 50, 30)},
            {"text": "好的", "bbox": (50, 150, 50, 30)},
        ]
        records = parse_messages(ocr, counterpart_name="张三", screen_width=400)
        assert len(records) == 1


class TestEdgeCases:
    def test_empty_input(self):
        records = parse_messages([], counterpart_name="张三", screen_width=400)
        assert records == []

    def test_single_message(self):
        ocr = [{"text": "你好", "bbox": (50, 100, 50, 30)}]
        records = parse_messages(ocr, counterpart_name="张三", screen_width=400)
        assert len(records) == 1
        assert records[0].role == "我"
        assert records[0].text == "你好"

    def test_all_duplicates(self):
        ocr = [
            {"text": "好的", "bbox": (50, 100, 50, 30)},
            {"text": "好的", "bbox": (50, 100, 50, 30)},
            {"text": "好的", "bbox": (50, 100, 50, 30)},
        ]
        records = parse_messages(ocr, counterpart_name="张三", screen_width=400)
        assert len(records) == 1
