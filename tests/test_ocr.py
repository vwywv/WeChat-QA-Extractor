import pytest
from unittest.mock import patch, MagicMock, PropertyMock
from src.ocr import recognize_text


def _make_obs(text, confidence, x, y, w, h):
    """Helper to create a mock VNRecognizedTextObservation."""
    obs = MagicMock()
    obs.topCandidates_ = lambda n: [MagicMock(string=text, confidence=confidence)]
    bb_mock = MagicMock()
    type(bb_mock).origin = PropertyMock(return_value=MagicMock(x=x, y=y))
    type(bb_mock).size = PropertyMock(return_value=MagicMock(width=w, height=h))
    obs.boundingBox = PropertyMock(return_value=bb_mock)
    return obs


class TestRecognizeText:
    def test_returns_list_of_dicts_with_text_and_bbox(self):
        mock_results = [_make_obs("你好", 0.95, 0.1, 0.2, 0.3, 0.05)]

        with patch("src.ocr._run_vision_ocr", return_value=mock_results):
            results = recognize_text("/tmp/test.png", image_width=400, image_height=800)

        assert len(results) == 1
        assert results[0]["text"] == "你好"
        assert isinstance(results[0]["bbox"], tuple)
        assert len(results[0]["bbox"]) == 4

    def test_bbox_converted_to_pixel_coordinates(self):
        mock_results = [_make_obs("测试", 0.9, 0.25, 0.5, 0.5, 0.1)]

        with patch("src.ocr._run_vision_ocr", return_value=mock_results):
            results = recognize_text("/tmp/test.png", image_width=400, image_height=800)

        bbox = results[0]["bbox"]
        assert bbox[0] == 100  # x = 0.25 * 400
        assert bbox[1] == 400  # y = 0.5 * 800
        assert bbox[2] == 200  # w = 0.5 * 400
        assert bbox[3] == 80   # h = 0.1 * 800

    def test_multiple_results(self):
        mock_results = [
            _make_obs("消息一", 0.9, 0.1, 0.1, 0.3, 0.05),
            _make_obs("消息二", 0.85, 0.5, 0.3, 0.3, 0.05),
        ]

        with patch("src.ocr._run_vision_ocr", return_value=mock_results):
            results = recognize_text("/tmp/test.png", image_width=400, image_height=800)

        assert len(results) == 2
        assert results[0]["text"] == "消息一"
        assert results[1]["text"] == "消息二"

    def test_empty_image_returns_empty_list(self):
        with patch("src.ocr._run_vision_ocr", return_value=[]):
            results = recognize_text("/tmp/empty.png", image_width=400, image_height=800)

        assert results == []

    def test_low_confidence_filtered(self):
        mock_results = [
            _make_obs("高置信", 0.95, 0.1, 0.1, 0.3, 0.05),
            _make_obs("低置信", 0.3, 0.5, 0.3, 0.3, 0.05),
        ]

        with patch("src.ocr._run_vision_ocr", return_value=mock_results):
            results = recognize_text("/tmp/test.png", image_width=400, image_height=800)

        assert len(results) == 1
        assert results[0]["text"] == "高置信"
