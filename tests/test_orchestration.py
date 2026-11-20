
from agents.orchestrator import BugOrchestrator


def test_multi_agent_orchestration():

    orchestrator = BugOrchestrator()

    result = orchestrator.analyze_bug(
        error_message="TypeError: unsupported operand type",
        source_code='result = "10" + 5',
        log_text='''Traceback (most recent call last):
  File "app.py", line 15, in calculate
    result = "10" + 5
TypeError: unsupported operand type(s)'''
    )

    # Validate overall orchestration
    assert result["status"] == "completed"

    # Validate Triage Agent
    triage = result["triage_analysis"]

    assert triage["severity"] == "Medium"
    assert triage["priority"]
    assert triage["affected_component"] is not None

    # Validate Log Analysis Agent
    log = result["log_analysis"]

    assert log["exception_type"] == "TypeError"
    assert log["failure_point"]["file"] == "app.py"
    assert log["failure_point"]["line"] == 15

    # Validate source code
    assert result["source_code"] == 'result = "10" + 5'
