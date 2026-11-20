
from agents.orchestrator import BugOrchestrator

orchestrator = BugOrchestrator()

result = orchestrator.analyze_bug(
    error_message="TypeError: unsupported operand type",
    source_code='result = "10" + 5',
    log_text='''Traceback (most recent call last):
  File "app.py", line 15, in calculate
    result = "10" + 5
TypeError: unsupported operand type(s)'''
)

print("\n===== MULTI-AGENT ANALYSIS =====")

print("\nTRIAGE AGENT")
for key, value in result["triage_analysis"].items():
    print(key, ":", value)

print("\nLOG ANALYSIS AGENT")
for key, value in result["log_analysis"].items():
    print(key, ":", value)

print("\nORCHESTRATOR STATUS:", result["status"])

# Validate both agents
assert result["triage_analysis"]["severity"] == "Medium"
assert result["log_analysis"]["exception_type"] == "TypeError"
assert result["log_analysis"]["failure_point"]["file"] == "app.py"
assert result["status"] == "completed"

print("\nTEST STATUS: PASSED")
