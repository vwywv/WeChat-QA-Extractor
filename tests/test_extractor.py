import pytest
from unittest.mock import patch, MagicMock, call
from src.parser import Record
from src.extractor import extract


class TestExtractionBasic:
    @patch("src.extractor.scroll_up")
    @patch("src.extractor.recognize_text")
    @patch("src.extractor.capture_region")
    @patch("src.extractor.cleanup_temp")
    def test_returns_records(self, mock_cleanup, mock_capture, mock_ocr, mock_scroll):
        mock_capture.return_value = "/tmp/wechat_qa_temp.png"

        # First call returns messages, subsequent calls return empty (no new messages)
        call_count = 0
        def ocr_side_effect(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return [{"text": "你好", "bbox": (50, 100, 50, 30)}]
            return []

        mock_ocr.side_effect = ocr_side_effect

        records = extract(
            region=(0, 0, 400, 600),
            counterpart_name="张三",
            stop_keyword=None,
            max_records=10,
            screen_width=400,
        )

        assert len(records) >= 1
        assert any(r.text == "你好" for r in records)


class TestStopConditions:
    @patch("src.extractor.scroll_up")
    @patch("src.extractor.recognize_text")
    @patch("src.extractor.capture_region")
    @patch("src.extractor.cleanup_temp")
    def test_stop_by_max_records(self, mock_cleanup, mock_capture, mock_ocr, mock_scroll):
        mock_capture.return_value = "/tmp/wechat_qa_temp.png"
        mock_ocr.return_value = [
            {"text": "消息1", "bbox": (50, 100, 50, 30)},
            {"text": "消息2", "bbox": (50, 150, 50, 30)},
            {"text": "消息3", "bbox": (50, 200, 50, 30)},
        ]

        records = extract(
            region=(0, 0, 400, 600),
            counterpart_name="张三",
            stop_keyword=None,
            max_records=3,
            screen_width=400,
        )

        assert len(records) >= 3

    @patch("src.extractor.scroll_up")
    @patch("src.extractor.recognize_text")
    @patch("src.extractor.capture_region")
    @patch("src.extractor.cleanup_temp")
    def test_stop_by_keyword(self, mock_cleanup, mock_capture, mock_ocr, mock_scroll):
        mock_capture.return_value = "/tmp/wechat_qa_temp.png"
        mock_ocr.return_value = [
            {"text": "那先这样吧", "bbox": (250, 100, 100, 30)},
        ]

        records = extract(
            region=(0, 0, 400, 600),
            counterpart_name="张三",
            stop_keyword="那先这样",
            max_records=100,
            screen_width=400,
        )

        assert any("那先这样" in r.text for r in records)


class TestHardLimit:
    @patch("src.extractor.scroll_up")
    @patch("src.extractor.recognize_text")
    @patch("src.extractor.capture_region")
    @patch("src.extractor.cleanup_temp")
    def test_scroll_hard_limit_not_exceeded(self, mock_cleanup, mock_capture, mock_ocr, mock_scroll):
        mock_capture.return_value = "/tmp/wechat_qa_temp.png"
        # Always return same messages (no new ones, but not empty — simulates stuck state)
        mock_ocr.return_value = [
            {"text": "重复", "bbox": (50, 100, 50, 30)},
        ]

        records = extract(
            region=(0, 0, 400, 600),
            counterpart_name="张三",
            stop_keyword=None,
            max_records=100,
            screen_width=400,
        )

        # max_scroll_attempts = max_records * 3 = 300
        assert mock_scroll.call_count <= 300


class TestCleanup:
    @patch("src.extractor.scroll_up")
    @patch("src.extractor.recognize_text")
    @patch("src.extractor.capture_region")
    @patch("src.extractor.cleanup_temp")
    def test_cleanup_called_on_success(self, mock_cleanup, mock_capture, mock_ocr, mock_scroll):
        mock_capture.return_value = "/tmp/wechat_qa_temp.png"
        mock_ocr.return_value = [
            {"text": "你好", "bbox": (50, 100, 50, 30)},
        ]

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
    def test_cleanup_called_on_keyboard_interrupt(self, mock_cleanup, mock_capture, mock_ocr, mock_scroll):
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
    def test_cleanup_called_on_exception(self, mock_cleanup, mock_capture, mock_ocr, mock_scroll):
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
