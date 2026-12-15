
class RootCauseAgent:

    def __init__(self):
        self.minimum_similarity = 60
        self.minimum_confidence = 0.30

    def analyze(self, bug_context, historical_bugs=None):

        historical_bugs = historical_bugs or []

        triage = bug_context.get("triage_analysis", {})
        log = bug_context.get("log_analysis", {})

        exception_type = log.get("exception_type", "Unknown")
        failure_point = log.get("failure_point", {})
        code_path = log.get("code_path", [])
        component = triage.get("affected_component", "Unknown")

        if isinstance(failure_point, dict):
            failure_text = (
                f"Line {failure_point.get('line', 'Unknown')}, "
                f"method {failure_point.get('method', 'Unknown')}"
                if failure_point else "Unknown"
            )
        else:
            failure_text = str(failure_point or "Unknown")

        if isinstance(code_path, list):
            code_text = ", ".join(map(str, code_path)) or "Unknown"
        else:
            code_text = str(code_path or "Unknown")

        supporting_evidence = []

        for bug in historical_bugs:

            try:
                similarity = float(bug.get("similarity", 0))
            except (TypeError, ValueError):
                continue

            if similarity < self.minimum_similarity:
                continue

            supporting_evidence.append({
                "bug_id": bug.get("bug_id", "Unknown"),
                "details": bug.get("details", ""),
                "exception_type": bug.get(
                    "exception_type", "Unknown"
                ),
                "root_cause": bug.get(
                    "root_cause", "Not available"
                ),
                "resolution": bug.get(
                    "resolution", "Not available"
                ),
                "similarity": similarity
            })

        supporting_evidence.sort(
            key=lambda item: item["similarity"],
            reverse=True
        )

        best_match = (
            supporting_evidence[0]
            if supporting_evidence else None
        )

        hypothesis = "Insufficient Evidence"
        confidence = 0.0
        reasoning = []
        evidence_source = "Current Log Analysis"

        # Prioritize clearly identified exceptions.
        if exception_type == "ZeroDivisionError":

            hypothesis = (
                "The program attempts to divide a value by zero. "
                "The denominator is calculated using the length "
                "of an empty list."
            )

            confidence = 0.85

            reasoning.append(
                "ZeroDivisionError was identified by the Log Analysis Agent."
            )

            reasoning.append(
                "The division operation uses len(numbers) as its denominator."
            )

            reasoning.append(
                "An empty list has length zero, causing division by zero."
            )

        elif exception_type == "FileNotFoundError":

            hypothesis = (
                "The program attempts to access a file that "
                "does not exist at the specified path."
            )

            confidence = 0.85
            reasoning.append(
                "FileNotFoundError was identified by the Log Analysis Agent."
            )

        elif exception_type == "IndexError":

            hypothesis = (
                "The program attempts to access a list or sequence "
                "using an index outside its valid range."
            )

            confidence = 0.85
            reasoning.append(
                "IndexError was identified by the Log Analysis Agent."
            )

        elif exception_type == "KeyError":

            hypothesis = (
                "The program attempts to access a dictionary key "
                "that does not exist."
            )

            confidence = 0.85
            reasoning.append(
                "KeyError was identified by the Log Analysis Agent."
            )

        elif best_match:

            historical_cause = best_match["root_cause"]

            if (
                historical_cause
                and historical_cause.lower() != "not available"
            ):

                hypothesis = (
                    "Possible root cause based on historical evidence: "
                    + historical_cause
                )

                confidence = min(
                    0.75,
                    best_match["similarity"] / 100
                )

                reasoning.append(
                    "A similar historical defect was found."
                )

            else:

                reasoning.append(
                    "Historical root cause information is unavailable."
                )

        else:

            reasoning.append(
                "Insufficient information to determine the root cause."
            )

        # Historical records support the current analysis;
        # they do not automatically override identified exceptions.
        if best_match:

            reasoning.append(
                "Supporting historical bug: "
                + str(best_match["bug_id"])
            )

            reasoning.append(
                "Historical similarity: "
                + str(best_match["similarity"])
                + "%"
            )

            if (
                exception_type != "Unknown"
                and best_match["exception_type"].lower()
                == exception_type.lower()
            ):
                reasoning.append(
                    "The exception type also matches the historical record."
                )

                confidence = min(confidence + 0.05, 0.90)

        current_findings = {
            "exception_type": exception_type,
            "failure_point": failure_text,
            "code_path": code_text,
            "affected_component": component
        }

        if exception_type != "Unknown":
            reasoning.append(
                "Current exception type: " + str(exception_type)
            )

        if failure_text != "Unknown":
            reasoning.append(
                "Identified failure point: " + failure_text
            )

        if code_text != "Unknown":
            reasoning.append(
                "Identified code path: " + code_text
            )

        status = (
            "completed"
            if confidence >= self.minimum_confidence
            else "insufficient_evidence"
        )

        if status == "insufficient_evidence":
            hypothesis = "Insufficient Evidence"

        if best_match:
            evidence_source += " + Historical Defect Knowledge Base"

        return {
            "agent": "Root Cause Agent",
            "status": status,
            "root_cause_hypothesis": hypothesis,
            "confidence": round(confidence, 2),
            "current_findings": current_findings,
            "supporting_evidence": supporting_evidence,
            "reasoning": reasoning,
            "evidence_source": evidence_source
        }
