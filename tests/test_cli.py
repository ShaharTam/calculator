import pytest

from calculator.cli import main


@pytest.mark.parametrize(
    "argv, expected",
    [
        (["6", "/", "3"], "2"),
        (["2", "+", "3"], "5"),
        (["0.1", "+", "0.2"], "0.3"),
        (["4", "*", "3"], "12"),
        (["5", "-", "8"], "-3"),
        (["-5", "+", "2"], "-3"),
        (["1", "+", "2", "+", "3"], "6"),
        (["2", "+", "3", "*", "4"], "14"),
        (["10", "-", "4", "-", "3"], "3"),
        (["0.1", "+", "0.2", "+", "0.3"], "0.6"),
    ],
)
def test_good_input_prints_result(argv, expected, capsys):
    assert main(argv) == 0
    captured = capsys.readouterr()
    assert captured.out.strip() == expected
    assert captured.err == ""


@pytest.mark.parametrize(
    "argv, message",
    [
        (["1", "/", "0"], "divide by zero"),
        (["1", "%", "2"], "Unknown operator"),
        (["abc", "+", "2"], "Not a number"),
        (["1", "+", "4", "/", "0", "+", "2"], "divide by zero"),
        (["1", "+", "2", "%", "3"], "Unknown operator"),
        (["1", "+", "2", "*", "x"], "Not a number"),
    ],
)
def test_bad_input_reports_error_and_returns_one(argv, message, capsys):
    assert main(argv) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert message in captured.err


@pytest.mark.parametrize(
    "argv", [[], ["1"], ["1", "+"], ["1", "+", "2", "*"], ["1", "2"]]
)
def test_wrong_number_of_arguments_exits_with_usage_error(argv, capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(argv)
    assert exit_info.value.code == 2
