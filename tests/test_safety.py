"""safety.py - 系统安全边界测试。

覆盖 PRD-001 和 issue 006 中的安全要求：
- extractor: 临时文件清理、滚动硬上限、KeyboardInterrupt 安全
- scroller: 坐标合法性、冷却间隔
- capture: 选区边界
- parser: 边界输入
"""

import pytest
from unittest.mock import patch, MagicMock, PropertyMock
from src.parser import Record, parse_messages
from src.scroller import scroll_up, COOLDOWN_SECONDS
from src.extractor import extract


class TestExtractorSafety:
    @patch("src.extractor.scroll_up")
    @patch("src.extractor.recognize_text")
    @patch("src.extractor.capture_region")
    @patch("src.extractor.cleanup_temp")
    def test_temp_file_cleaned_on_success(self, mock_cleanup, mock_capture, mock_ocr, mock_scroll):
        mock_capture.return_value = "/tmp/wechat_qa_temp.png"
        mock_ocr.return_value = [{"text": "ok", "bbox": (50, 100, 50, 30)}]

        extract(
            region=(0, 0, 400, 600),
            counterpart_name="张三",
            stop_keyword=None,
            max_records=10,
            screen_width=400,
        )

        mock_cleanup.assert_called()

    @patch("src.extractor.scroll_up")
    @patch("src.extractor.recognize_text")
    @patch("src.extractor.capture_region")
    @patch("src.extractor.cleanup_temp")
    def test_temp_file_cleaned_on_keyboard_interrupt(self, mock_cleanup, mock_capture, mock_ocr, mock_scroll):
        mock_capture.return_value = "/tmp/wechat_qa_temp.png"
        mock_ocr.side_effect = KeyboardInterrupt()

        with pytest.raises(KeyboardInterrupt):
            extract(
                region=(0, 0, 400, 600),
                counterpart_name="张三",
                stop_keyword=None,
                max_records=10,
                screen_width=400,
            )

        mock_cleanup.assert_called()

    @patch("src.extractor.scroll_up")
    @patch("src.extractor.recognize_text")
    @patch("src.extractor.capture_region")
    @patch("src.extractor.cleanup_temp")
    def test_temp_file_cleaned_on_runtime_error(self, mock_cleanup, mock_capture, mock_ocr, mock_scroll):
        mock_capture.return_value = "/tmp/wechat_qa_temp.png"
        mock_ocr.side_effect = RuntimeError("OCR 失败")

        with pytest.raises(RuntimeError):
            extract(
                region=(0, 0, 400, 600),
                counterpart_name="张三",
                stop_keyword=None,
                max_records=10,
                screen_width=400,
            )

        mock_cleanup.assert_called()

    @patch("src.extractor.scroll_up")
    @patch("src.extractor.recognize_text")
    @patch("src.extractor.capture_region")
    @patch("src.extractor.cleanup_temp")
    def test_scroll_hard_limit_respected(self, mock_cleanup, mock_capture, mock_ocr, mock_scroll):
        mock_capture.return_value = "/tmp/wechat_qa_temp.png"
        # Always return same messages — dedup means no new records, but loop continues
        mock_ocr.return_value = [{"text": "same", "bbox": (50, 100, 50, 30)}]

        max_records = 5
        extract(
            region=(0, 0, 400, 600),
            counterpart_name="张三",
            stop_keyword=None,
            max_records=max_records,
            screen_width=400,
        )

        # max_scroll_attempts = max_records * 3 = 15
        assert mock_scroll.call_count <= max_records * 3


class TestScrollerSafety:
    @patch("src.scroller.Quartz")
    @patch("src.scroller.time.sleep")
    def test_negative_x_raises(self, mock_sleep, mock_quartz):
        with pytest.raises(ValueError, match="坐标不能为负数"):
            scroll_up(x=-1, y=100)

    @patch("src.scroller.Quartz")
    @patch("src.scroller.time.sleep")
    def test_negative_y_raises(self, mock_sleep, mock_quartz):
        with pytest.raises(ValueError, match="坐标不能为负数"):
            scroll_up(x=100, y=-1)

    @patch("src.scroller.Quartz")
    @patch("src.scroller.time.sleep")
    def test_cooldown_is_positive(self, mock_sleep, mock_quartz):
        scroll_up(x=200, y=400)
        mock_sleep.assert_called_once_with(COOLDOWN_SECONDS)

    @patch("src.scroller.Quartz")
    @patch("src.scroller.time.sleep")
    def test_cooldown_seconds_is_reasonable(self, mock_sleep, mock_quartz):
        assert COOLDOWN_SECONDS > 0
        assert COOLDOWN_SECONDS <= 5


class TestParserSafety:
    def test_empty_input_returns_empty(self):
        records = parse_messages([], counterpart_name="张三", screen_width=400)
        assert records == []

    def test_all_noise_returns_empty(self):
        ocr = [
            {"text": "上午 10:32", "bbox": (180, 50, 60, 20)},
            {"text": "你撤回了一条消息", "bbox": (150, 80, 120, 20)},
        ]
        records = parse_messages(ocr, counterpart_name="张三", screen_width=400)
        assert records == []

    def test_all_duplicates_returns_single(self):
        ocr = [
            {"text": "重复", "bbox": (50, 100, 50, 30)},
            {"text": "重复", "bbox": (50, 150, 50, 30)},
            {"text": "重复", "bbox": (50, 200, 50, 30)},
        ]
        records = parse_messages(ocr, counterpart_name="张三", screen_width=400)
        assert len(records) == 1

    def test_whitespace_only_filtered(self):
        ocr = [{"text": "   ", "bbox": (50, 100, 50, 30)}]
        records = parse_messages(ocr, counterpart_name="张三", screen_width=400)
        assert records == []

    def test_large_screen_width_works(self):
        ocr = [{"text": "消息", "bbox": (100, 100, 50, 30)}]
        records = parse_messages(ocr, counterpart_name="张三", screen_width=3840)
        assert len(records) == 1
        assert records[0].role == "我"
