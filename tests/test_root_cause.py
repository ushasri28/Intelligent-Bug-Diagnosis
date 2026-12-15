
from agents.root_cause_agent import RootCauseAgent


agent = RootCauseAgent()


# Test 1: Historical evidence available
bug_context = {
    "error_message": "TypeError: unsupported operand type",
    "source_code": 'result = "10" + 5',
    "triage_analysis": {
        "severity": "Medium",
        "priority": "P3",
        "affected_component": "Backend"
    },
    "log_analysis": {
        "exception_type": "TypeError",
        "failure_point": "app.py line 15",
        "code_path": "calculate"
    }
}

historical_bugs = [
    {
        "bug_id": "BUG002",
        "details": "TypeError caused by incompatible data types",
        "root_cause": "Attempting to combine a string and integer",
        "resolution": "Convert the integer to a string before concatenation",
        "exception_type": "TypeError",
        "similarity": 78.5
    }
]

result = agent.analyze(
    bug_context,
    historical_bugs
)

print("\n===== ROOT CAUSE AGENT TEST 1 =====")
print("Status:", result["status"])
print("Hypothesis:", result["root_cause_hypothesis"])
print("Confidence:", result["confidence"])
print("Evidence:", result["supporting_evidence"])
print("Reasoning:", result["reasoning"])


# Test 2: No historical evidence
result2 = agent.analyze(
    bug_context,
    []
)

print("\n===== ROOT CAUSE AGENT TEST 2 =====")
print("Status:", result2["status"])
print("Hypothesis:", result2["root_cause_hypothesis"])
print("Confidence:", result2["confidence"])
