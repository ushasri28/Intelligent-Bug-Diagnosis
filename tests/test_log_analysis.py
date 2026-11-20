
import pytest

from agents.log_analysis_agent import LogAnalysisAgent


@pytest.mark.parametrize(
    "name, log, expected_exception",
    [
        (
            "TypeError Test",
            '''Traceback (most recent call last):
  File "app.py", line 15, in calculate
    result = "10" + 5
TypeError: unsupported operand type(s)''',
            "TypeError"
        ),
        (
            "ValueError Test",
            '''Traceback (most recent call last):
  File "calculator.py", line 22, in divide
    number = int("abc")
ValueError: invalid literal for int()''',
            "ValueError"
        ),
        (
            "FileNotFoundError Test",
            '''Traceback (most recent call last):
  File "upload.py", line 30, in read_file
    open("data.txt")
FileNotFoundError: file not found''',
            "FileNotFoundError"
        ),
        (
            "Empty Log Test",
            "",
            "Not Available"
        )
    ]
)
def test_log_analysis(name, log, expected_exception):

    agent = LogAnalysisAgent()

    result = agent.analyze(log)

    assert result["exception_type"] == expected_exception

    assert "error_message" in result
    assert "failure_point" in result
    assert "code_path" in result
    assert "confidence" in result

    assert isinstance(result["failure_point"], dict)
    assert isinstance(result["code_path"], list)
    assert 0 <= result["confidence"] <= 1
