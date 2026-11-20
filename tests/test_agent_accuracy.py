
from agents.triage_agent import TriageAgent
from agents.log_analysis_agent import LogAnalysisAgent


triage_agent = TriageAgent()
log_agent = LogAnalysisAgent()


# Test dataset with expected results
test_cases = [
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


def validate_triage():

    correct_severity = 0
    correct_priority = 0
    correct_component = 0

    print("\n===== TRIAGE AGENT VALIDATION =====")

    for case in test_cases:

        result = triage_agent.analyze(
            error_message=case["error"]
        )

        severity_match = result["severity"] == case["severity"]
        priority_match = result["priority"] == case["priority"]
        component_match = (
            result["affected_component"] == case["component"]
        )

        correct_severity += severity_match
        correct_priority += priority_match
        correct_component += component_match

        print(f"\nTest: {case['name']}")
        print("Predicted:", result)
        print("Severity:", "PASS" if severity_match else "FAIL")
        print("Priority:", "PASS" if priority_match else "FAIL")
        print("Component:", "PASS" if component_match else "FAIL")

    total = len(test_cases)

    print("\n===== TRIAGE ACCURACY =====")
    print("Severity Accuracy:", round(correct_severity / total * 100, 2), "%")
    print("Priority Accuracy:", round(correct_priority / total * 100, 2), "%")
    print("Component Accuracy:", round(correct_component / total * 100, 2), "%")


def validate_log_analysis():

    log_cases = [
        {
            "name": "TypeError",
            "log": '''Traceback (most recent call last):
  File "app.py", line 15, in calculate
    result = "10" + 5
TypeError: unsupported operand type'''
        },
        {
            "name": "ValueError",
            "log": '''Traceback (most recent call last):
  File "calculator.py", line 22, in divide
    number = int("abc")
ValueError: invalid literal for int()'''
        },
        {
            "name": "FileNotFoundError",
            "log": '''Traceback (most recent call last):
  File "upload.py", line 30, in read_file
    open("data.txt")
FileNotFoundError: file not found'''
        }
    ]

    correct_exception = 0
    correct_file = 0
    correct_line = 0

    print("\n===== LOG ANALYSIS VALIDATION =====")

    for case in log_cases:

        result = log_agent.analyze(case["log"])

        expected_exception = case["name"]
        expected_file = {
            "TypeError": "app.py",
            "ValueError": "calculator.py",
            "FileNotFoundError": "upload.py"
        }[expected_exception]

        expected_line = {
            "TypeError": 15,
            "ValueError": 22,
            "FileNotFoundError": 30
        }[expected_exception]

        exception_match = (
            result["exception_type"] == expected_exception
        )

        failure_point = result["failure_point"]

        file_match = failure_point.get("file") == expected_file
        line_match = failure_point.get("line") == expected_line

        correct_exception += exception_match
        correct_file += file_match
        correct_line += line_match

        print(f"\nTest: {case['name']}")
        print("Predicted:", result)
        print("Exception:", "PASS" if exception_match else "FAIL")
        print("File:", "PASS" if file_match else "FAIL")
        print("Line:", "PASS" if line_match else "FAIL")

    total = len(log_cases)

    print("\n===== LOG ANALYSIS ACCURACY =====")
    print("Exception Accuracy:", round(correct_exception / total * 100, 2), "%")
    print("File Extraction Accuracy:", round(correct_file / total * 100, 2), "%")
    print("Line Extraction Accuracy:", round(correct_line / total * 100, 2), "%")


if __name__ == "__main__":
    validate_triage()
    validate_log_analysis()
