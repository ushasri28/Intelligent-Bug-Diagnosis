
from agents.triage_agent import TriageAgent
from agents.log_analysis_agent import LogAnalysisAgent


class BugOrchestrator:

    def __init__(self):
        self.triage_agent = TriageAgent()
        self.log_agent = LogAnalysisAgent()

    def analyze_bug(
        self,
        error_message="",
        source_code="",
        file_content="",
        log_text=""
    ):

        # Combine available bug information
        combined_input = "\n".join([
            error_message or "",
            source_code or "",
            file_content or "",
            log_text or ""
        ])

        # Run Triage Agent
        try:
            triage_result = self.triage_agent.analyze(
                error_message=combined_input
            )
        except Exception as error:
            triage_result = {
                "error": str(error),
                "status": "failed"
            }

        # Run Log Analysis Agent
        try:
            analysis_log = log_text or error_message or file_content or ""

            log_result = self.log_agent.analyze(analysis_log)
        except Exception as error:
            log_result = {
                "error": str(error),
                "status": "failed"
            }

        # Combine both agent results
        bug_context = {
            "triage_analysis": triage_result,
            "log_analysis": log_result,
            "source_code": source_code,
            "status": "completed"
        }

        if (
            triage_result.get("status") == "failed"
            or log_result.get("status") == "failed"
        ):
            bug_context["status"] = "partial"

        return bug_context
