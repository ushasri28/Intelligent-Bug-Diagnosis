
import pytest

from agents.triage_agent import TriageAgent


@pytest.mark.parametrize(
    "name, error, expected_severity",
    [
        (
            "Critical Database Failure",
            "Database corruption detected. System crash.",
            "Critical"
        ),
        (
            "High Server Error",
            "Server connection refused. Service unavailable.",
            "High"
        ),
        (
            "Medium Python Error",
            "TypeError: unsupported operand type.",
            "Medium"
        ),
        (
            "Low Warning",
            "Deprecated warning in the interface.",
            "Low"
        )
    ]
)
def test_triage_severity(name, error, expected_severity):

    agent = TriageAgent()

    result = agent.analyze(
        error_message=error
    )

    assert result["severity"] == expected_severity
    assert result["priority"]
    assert result["affected_component"] is not None
    assert 0 <= result["confidence"] <= 1
    assert result["reasoning"]
