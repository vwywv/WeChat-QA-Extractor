import time
import pytest
from unittest.mock import patch, MagicMock, call
from src.scroller import scroll_up, COOLDOWN_SECONDS


class TestScrollUp:
    @patch("src.scroller.Quartz")
    @patch("src.scroller.time.sleep")
    def test_posts_scroll_event(self, mock_sleep, mock_quartz):
        scroll_up(x=200, y=400)
        mock_quartz.CGEventCreateScrollWheelEvent.assert_called_once()
        mock_quartz.CGEventPost.assert_called_once()

    @patch("src.scroller.Quartz")
    @patch("src.scroller.time.sleep")
    def test_cooldown_applied(self, mock_sleep, mock_quartz):
        scroll_up(x=200, y=400)
        mock_sleep.assert_called_once_with(COOLDOWN_SECONDS)

    @patch("src.scroller.Quartz")
    @patch("src.scroller.time.sleep")
    def test_negative_x_rejected(self, mock_sleep, mock_quartz):
        with pytest.raises(ValueError):
            scroll_up(x=-1, y=400)

    @patch("src.scroller.Quartz")
    @patch("src.scroller.time.sleep")
    def test_negative_y_rejected(self, mock_sleep, mock_quartz):
        with pytest.raises(ValueError):
            scroll_up(x=200, y=-1)

    @patch("src.scroller.Quartz")
    @patch("src.scroller.time.sleep")
    def test_zero_scroll_amount(self, mock_sleep, mock_quartz):
        scroll_up(x=200, y=400, amount=0)
        mock_quartz.CGEventCreateScrollWheelEvent.assert_called_once()
