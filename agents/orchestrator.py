
from agents.triage_agent import TriageAgent
from agents.log_analysis_agent import LogAnalysisAgent
from agents.root_cause_agent import RootCauseAgent
from agents.duplicate_detection_agent import DuplicateDetectionAgent
from agents.remediation_agent import RemediationAgent


class BugOrchestrator:

    def __init__(self):
        self.triage_agent = TriageAgent()
        self.log_agent = LogAnalysisAgent()
        self.root_cause_agent = RootCauseAgent()
        self.duplicate_agent = DuplicateDetectionAgent()
        self.remediation_agent = RemediationAgent()

    def analyze_bug(
        self,
        error_message="",
        source_code="",
        file_content="",
        log_text="",
        historical_bugs=None
    ):

        historical_bugs = historical_bugs or []

        combined_input = "\n".join([
            error_message or "",
            source_code or "",
            file_content or "",
            log_text or ""
        ])

        # 1. Triage Agent
        try:
            triage_result = self.triage_agent.analyze(
                error_message=combined_input
            )
        except Exception as error:
            triage_result = {
                "status": "failed",
                "error": str(error)
            }

        # 2. Log Analysis Agent
        try:
            analysis_log = "\n".join(
                value for value in [
                    log_text,
                    source_code,
                    file_content,
                    error_message
                ]
                if value and value.strip()
            )

            log_result = self.log_agent.analyze(
                analysis_log,
                source_code=source_code or file_content
            )

        except Exception as error:
            log_result = {
                "status": "failed",
                "error": str(error)
            }

        bug_context = {
            "error_message": error_message,
            "source_code": source_code,
            "file_content": file_content,
            "triage_analysis": triage_result,
            "log_analysis": log_result,
            "status": "completed"
        }

        if (
            triage_result.get("status") == "failed"
            or log_result.get("status") == "failed"
        ):
            bug_context["status"] = "partial"

        # 3. Root Cause Agent
        try:
            root_cause_result = self.root_cause_agent.analyze(
                bug_context,
                historical_bugs
            )
        except Exception as error:
            root_cause_result = {
                "agent": "Root Cause Agent",
                "status": "failed",
                "error": str(error)
            }

        # 4. Duplicate Detection Agent
        try:
            duplicate_result = self.duplicate_agent.analyze(
                historical_bugs
            )
        except Exception as error:
            duplicate_result = {
                "agent": "Duplicate Detection Agent",
                "status": "failed",
                "error": str(error)
            }

        # 5. Remediation Agent
        try:
            remediation_result = self.remediation_agent.analyze(
                bug_context,
                root_cause_result,
                duplicate_result
            )
        except Exception as error:
            remediation_result = {
                "agent": "Remediation Agent",
                "status": "failed",
                "error": str(error)
            }

        return {
            **bug_context,
            "root_cause_analysis": root_cause_result,
            "duplicate_analysis": duplicate_result,
            "remediation_analysis": remediation_result
        }
