import pytest
from unittest.mock import patch, MagicMock, call
from src.cli import format_records, run


class TestFormatRecords:
    def test_format_me_message(self):
        from src.parser import Record
        records = [Record(role="我", text="你好")]
        result = format_records(records, counterpart_name="张三")
        assert "[我]: 你好" in result

    def test_format_counterpart_message(self):
        from src.parser import Record
        records = [Record(role="张三", text="好的")]
        result = format_records(records, counterpart_name="张三")
        assert "[张三]: 好的" in result

    def test_format_multiple_records(self):
        from src.parser import Record
        records = [
            Record(role="我", text="下午开会吗"),
            Record(role="张三", text="开，几点"),
            Record(role="我", text="两点"),
        ]
        result = format_records(records, counterpart_name="张三")
        lines = result.strip().split("\n")
        assert len(lines) == 4  # header + 3 records
        assert "[我]: 下午开会吗" in lines[1]
        assert "[张三]: 开，几点" in lines[2]
        assert "[我]: 两点" in lines[3]

    def test_format_empty_records(self):
        result = format_records([], counterpart_name="张三")
        assert result == ""

    def test_format_has_header(self):
        from src.parser import Record
        records = [Record(role="我", text="你好")]
        result = format_records(records, counterpart_name="张三")
        assert result.startswith("【已为您结构化当前微信上下文】")


class TestRunFlow:
    @patch("src.cli.pyperclip")
    @patch("src.cli.extract")
    @patch("src.cli.select_region")
    @patch("builtins.input")
    def test_happy_path(self, mock_input, mock_select, mock_extract, mock_clipboard):
        from src.parser import Record
        mock_select.return_value = MagicMock(x=0, y=0, w=400, h=600)
        mock_input.side_effect = ["张三", "", "10", "yes"]
        mock_extract.return_value = [Record(role="我", text="你好")]

        run()

        mock_extract.assert_called_once()
        mock_clipboard.copy.assert_called_once()
        assert "[我]: 你好" in mock_clipboard.copy.call_args[0][0]

    @patch("src.cli.select_region")
    @patch("builtins.input")
    def test_cancel_if_not_confirmed(self, mock_input, mock_select):
        mock_select.return_value = MagicMock(x=0, y=0, w=400, h=600)
        mock_input.side_effect = ["张三", "", "10", "no"]

        with pytest.raises(SystemExit):
            run()

    @patch("src.cli.select_region")
    @patch("builtins.input")
    def test_cancel_if_no_region(self, mock_input, mock_select):
        mock_select.return_value = None

        with pytest.raises(SystemExit):
            run()

    @patch("src.cli.pyperclip")
    @patch("src.cli.extract")
    @patch("src.cli.select_region")
    @patch("builtins.input")
    def test_stop_keyword_passed(self, mock_input, mock_select, mock_extract, mock_clipboard):
        from src.parser import Record
        mock_select.return_value = MagicMock(x=0, y=0, w=400, h=600)
        mock_input.side_effect = ["张三", "那先这样", "100", "yes"]
        mock_extract.return_value = []

        run()

        call_kwargs = mock_extract.call_args
        assert call_kwargs[1]["stop_keyword"] == "那先这样"

    @patch("src.cli.pyperclip")
    @patch("src.cli.extract")
    @patch("src.cli.select_region")
    @patch("builtins.input")
    def test_skip_keyword_by_enter(self, mock_input, mock_select, mock_extract, mock_clipboard):
        from src.parser import Record
        mock_select.return_value = MagicMock(x=0, y=0, w=400, h=600)
        mock_input.side_effect = ["张三", "", "10", "yes"]
        mock_extract.return_value = []

        run()

        call_kwargs = mock_extract.call_args
        assert call_kwargs[1]["stop_keyword"] is None
