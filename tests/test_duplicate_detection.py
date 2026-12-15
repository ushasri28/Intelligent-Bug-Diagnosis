
from agents.duplicate_detection_agent import DuplicateDetectionAgent


agent = DuplicateDetectionAgent()


historical_bugs = [
    {
        "bug_id": "BUG001",
        "details": "TypeError caused by incompatible data types",
        "exception_type": "TypeError",
        "root_cause": "String and integer concatenation",
        "resolution": "Convert integer to string",
        "similarity": 89.5
    },
    {
        "bug_id": "BUG002",
        "details": "Another bug involving data type mismatch",
        "exception_type": "TypeError",
        "root_cause": "Incorrect type conversion",
        "resolution": "Validate input types",
        "similarity": 62.0
    },
    {
        "bug_id": "BUG003",
        "details": "Database connection failure",
        "exception_type": "ConnectionError",
        "root_cause": "Database unavailable",
        "resolution": "Restart database service",
        "similarity": 30.0
    }
]


result = agent.analyze(historical_bugs)


print("\n===== DUPLICATE DETECTION TEST =====")
print("Overall Status:", result["duplicate_status"])
print("Total Matches:", result["total_matches"])

for bug in result["matching_bugs"]:

    print("\nBug ID:", bug["bug_id"])
    print("Status:", bug["status"])
    print("Similarity:", bug["similarity"], "%")
    print("Root Cause:", bug["root_cause"])
    print("Resolution:", bug["resolution"])
    print("Explanation:", bug["explanation"])


# Test with no matching bugs
result2 = agent.analyze([])

print("\n===== UNMATCHED BUG TEST =====")
print("Overall Status:", result2["duplicate_status"])
