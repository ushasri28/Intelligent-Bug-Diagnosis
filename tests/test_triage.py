
from agents.triage_agent import TriageAgent


# Initialize Triage Agent
agent = TriageAgent()


# Sample bug reports
test_cases = [
    {
        "name": "Critical Database Failure",
        "error": "Database corruption detected. System crash.",
        "expected_severity": "Critical"
    },
    {
        "name": "High Server Error",
        "error": "Server connection refused. Service unavailable.",
        "expected_severity": "High"
    },
    {
        "name": "Medium Python Error",
        "error": "TypeError: unsupported operand type.",
        "expected_severity": "Medium"
    },
    {
        "name": "Low Warning",
        "error": "Deprecated warning in the interface.",
        "expected_severity": "Low"
    }
]


# Run tests
for test in test_cases:

    result = agent.analyze(
        error_message=test["error"]
    )

    print("\nTest:", test["name"])
    print("Expected:", test["expected_severity"])
    print("Predicted:", result["severity"])
    print("Priority:", result["priority"])
    print("Component:", result["affected_component"])
    print("Confidence:", result["confidence"])
    print("Reasoning:", result["reasoning"])

    if result["severity"] == test["expected_severity"]:
        print("Status: PASSED")
    else:
        print("Status: FAILED")
