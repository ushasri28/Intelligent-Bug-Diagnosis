
import pytest

from agents.triage_agent import TriageAgent
from agents.log_analysis_agent import LogAnalysisAgent


TRIAGE_CASES = [
    {
        "name": "Critical Database Bug",
        "error": "System crash. Database corruption detected.",
        "severity": "Critical",
        "priority": "P1",
        "component": "Database"
    },
    {
        "name": "High API Connection Bug",
        "error": "Connection refused. API request timeout.",
        "severity": "High",
        "priority": "P2",
        "component": "API"
    },
    {
        "name": "Medium Python TypeError",
        "error": "TypeError in Python function. Invalid input.",
        "severity": "Medium",
        "priority": "P3",
        "component": "Backend"
    },
    {
        "name": "Low Frontend Warning",
        "error": "Deprecated warning. Minor display issue in interface.",
        "severity": "Low",
        "priority": "P4",
        "component": "Frontend"
    }
]


LOG_CASES = [
    {
        "name": "TypeError",
        "log": '''Traceback (most recent call last):
  File "app.py", line 15, in calculate
    result = "10" + 5
TypeError: unsupported operand type''',
        "file": "app.py",
        "line": 15
    },
    {
        "name": "ValueError",
        "log": '''Traceback (most recent call last):
  File "calculator.py", line 22, in divide
    number = int("abc")
ValueError: invalid literal for int()''',
        "file": "calculator.py",
        "line": 22
    },
    {
        "name": "FileNotFoundError",
        "log": '''Traceback (most recent call last):
  File "upload.py", line 30, in read_file
    open("data.txt")
FileNotFoundError: file not found''',
        "file": "upload.py",
        "line": 30
    }
]


def evaluate_agent_accuracy():

    triage_agent = TriageAgent()
    log_agent = LogAnalysisAgent()

    severity_correct = 0
    priority_correct = 0
    component_correct = 0

    for case in TRIAGE_CASES:

        result = triage_agent.analyze(
            error_message=case["error"]
        )

        severity_correct += result["severity"] == case["severity"]
        priority_correct += result["priority"] == case["priority"]
        component_correct += (
            result["affected_component"] == case["component"]
        )

    exception_correct = 0
    file_correct = 0
    line_correct = 0

    for case in LOG_CASES:

        result = log_agent.analyze(case["log"])

        exception_correct += (
            result["exception_type"] == case["name"]
        )

        file_correct += (
            result["failure_point"].get("file") == case["file"]
        )

        line_correct += (
            result["failure_point"].get("line") == case["line"]
        )

    def accuracy(correct, total):
        return round(correct / total * 100, 2) if total else 0

    return {
        "severity_accuracy": accuracy(severity_correct, len(TRIAGE_CASES)),
        "priority_accuracy": accuracy(priority_correct, len(TRIAGE_CASES)),
        "component_accuracy": accuracy(component_correct, len(TRIAGE_CASES)),
        "exception_accuracy": accuracy(exception_correct, len(LOG_CASES)),
        "file_accuracy": accuracy(file_correct, len(LOG_CASES)),
        "line_accuracy": accuracy(line_correct, len(LOG_CASES))
    }


# Pytest: four triage test cases
@pytest.mark.parametrize("case", TRIAGE_CASES, ids=lambda c: c["name"])
def test_triage_agent_accuracy(case):

    agent = TriageAgent()

    result = agent.analyze(error_message=case["error"])

    assert result["severity"] == case["severity"]
    assert result["priority"] == case["priority"]
    assert result["affected_component"] == case["component"]


# Pytest: three log analysis test cases
@pytest.mark.parametrize("case", LOG_CASES, ids=lambda c: c["name"])
def test_log_analysis_accuracy(case):

    agent = LogAnalysisAgent()

    result = agent.analyze(case["log"])

    assert result["exception_type"] == case["name"]
    assert result["failure_point"].get("file") == case["file"]
    assert result["failure_point"].get("line") == case["line"]


def test_agent_accuracy_metrics():

    results = evaluate_agent_accuracy()

    for value in results.values():
        assert 0 <= value <= 100


# Standalone execution
def main():

    results = evaluate_agent_accuracy()

    print("\n===== AGENT ACCURACY RESULTS =====")

    for metric, value in results.items():
        print(f"{metric.replace('_', ' ').title()}: {value}%")

    print("\nAgent accuracy evaluation completed.")


if __name__ == "__main__":
    main()
