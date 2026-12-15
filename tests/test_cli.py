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
    ],
)
def test_bad_input_reports_error_and_returns_one(argv, message, capsys):
    assert main(argv) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert message in captured.err


def test_wrong_number_of_arguments_exits_with_usage_error(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["1", "+"])
    assert exit_info.value.code == 2
