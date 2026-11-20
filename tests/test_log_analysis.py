
from agents.log_analysis_agent import LogAnalysisAgent

agent = LogAnalysisAgent()

test_cases = [
    {
        "name": "TypeError Test",
        "log": '''Traceback (most recent call last):
  File "app.py", line 15, in calculate
    result = "10" + 5
TypeError: unsupported operand type(s)'''
    },
    {
        "name": "ValueError Test",
        "log": '''Traceback (most recent call last):
  File "calculator.py", line 22, in divide
    number = int("abc")
ValueError: invalid literal for int()'''
    },
    {
        "name": "FileNotFoundError Test",
        "log": '''Traceback (most recent call last):
  File "upload.py", line 30, in read_file
    open("data.txt")
FileNotFoundError: file not found'''
    },
    {
        "name": "Empty Log Test",
        "log": ""
    }
]

for test in test_cases:
    result = agent.analyze(test["log"])

    print("\\nTest:", test["name"])
    print("Exception:", result["exception_type"])
    print("Error:", result["error_message"])
    print("Failure Point:", result["failure_point"])
    print("Code Path:", result["code_path"])
    print("Confidence:", result["confidence"])

    if test["name"] == "Empty Log Test":
        passed = result["exception_type"] == "Not Available"
    else:
        passed = result["exception_type"] != "Unknown"

    print("Status:", "PASSED" if passed else "FAILED")

