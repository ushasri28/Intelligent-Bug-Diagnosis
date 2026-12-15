
from agents.remediation_agent import RemediationAgent


agent = RemediationAgent()


bug_context = {
    "triage_analysis": {
        "severity": "Medium",
        "priority": "P3",
        "affected_component": "Backend"
    },
    "log_analysis": {
        "exception_type": "TypeError"
    }
}


root_cause_result = {
    "root_cause_hypothesis": (
        "Possible root cause: "
        "Attempting to combine a string and integer"
    ),
    "supporting_evidence": [
        {
            "bug_id": "BUG001",
            "similarity": 89.5,
            "resolution": "Convert integer to string"
        }
    ]
}


duplicate_result = {
    "duplicate_status": "Likely Duplicate",
    "matching_bugs": [
        {
            "bug_id": "BUG001",
            "similarity": 89.5,
            "resolution": "Convert integer to string"
        }
    ]
}


# Test 1: Historical evidence available
result = agent.analyze(
    bug_context,
    root_cause_result,
    duplicate_result
)

print("\n===== REMEDIATION TEST 1 =====")
print("Status:", result["status"])
print("Root Cause:", result["root_cause_reference"])
print("Total Recommendations:", result["total_recommendations"])

for recommendation in result["recommendations"]:

    print("\nRecommendation:", recommendation["recommendation"])
    print("Source:", recommendation["source"])
    print("Supporting Bug:", recommendation["supporting_bug_id"])
    print("Confidence:", recommendation["confidence"])
    print("Reason:", recommendation["reason"])


# Test 2: No historical evidence
result2 = agent.analyze(
    bug_context,
    {
        "root_cause_hypothesis": "Insufficient Evidence",
        "supporting_evidence": []
    },
    {
        "duplicate_status": "New / Unmatched",
        "matching_bugs": []
    }
)

print("\n===== REMEDIATION TEST 2 =====")
print("Status:", result2["status"])
print("Total Recommendations:", result2["total_recommendations"])

for recommendation in result2["recommendations"]:
    print("Source:", recommendation["source"])
    print("Recommendation:", recommendation["recommendation"])
