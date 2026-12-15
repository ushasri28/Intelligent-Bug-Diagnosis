
class RemediationAgent:

    def __init__(self):
        self.minimum_similarity = 50

    def analyze(
        self,
        bug_context,
        root_cause_result,
        duplicate_result
    ):

        triage = bug_context.get("triage_analysis", {})
        log = bug_context.get("log_analysis", {})

        exception_type = log.get(
            "exception_type", "Unknown"
        )

        component = triage.get(
            "affected_component", "Unknown"
        )

        root_cause = root_cause_result.get(
            "root_cause_hypothesis",
            "Insufficient Evidence"
        )

        recommendations = []
        used_resolutions = set()

        # 1. Use historical resolutions
        evidence = root_cause_result.get(
            "supporting_evidence", []
        )

        duplicate_matches = duplicate_result.get(
            "matching_bugs", []
        )

        all_historical_bugs = evidence + duplicate_matches

        for bug in all_historical_bugs:

            similarity = float(
                bug.get("similarity", 0)
            )

            resolution = bug.get(
                "resolution", "Not available"
            )

            if similarity < self.minimum_similarity:
                continue

            if (
                not resolution
                or resolution.lower() == "not available"
                or resolution in used_resolutions
            ):
                continue

            used_resolutions.add(resolution)

            recommendations.append({
                "recommendation": resolution,
                "source": "Historical Evidence",
                "supporting_bug_id": bug.get(
                    "bug_id", "Unknown"
                ),
                "confidence": round(
                    min(0.90, similarity / 100), 2
                ),
                "reason": (
                    "This recommendation is based on a "
                    "historical defect with similar characteristics."
                )
            })

        # 2. General best-practice suggestions
        best_practices = {

            "TypeError": (
                "Check the data types of variables before "
                "performing operations. Apply explicit type "
                "conversion where necessary."
            ),

            "IndexError": (
                "Validate list or array boundaries before "
                "accessing elements. Check indexes against "
                "the collection length."
            ),

            "KeyError": (
                "Verify that the requested dictionary key exists. "
                "Use safe access methods such as dict.get() "
                "where appropriate."
            ),

            "ZeroDivisionError": (
                "Validate the denominator before division. "
                "Handle zero values explicitly."
            ),

            "FileNotFoundError": (
                "Verify the file path and file existence before "
                "reading. Handle missing files with appropriate "
                "exception handling."
            ),

            "ValueError": (
                "Validate input values before processing. "
                "Check that supplied values meet the expected "
                "format and range."
            ),

            "ConnectionError": (
                "Check network connectivity and service availability. "
                "Use appropriate timeout handling and controlled "
                "retry mechanisms."
            )
        }

        if exception_type in best_practices:

            practice = best_practices[exception_type]

            recommendations.append({
                "recommendation": practice,
                "source": "General Best Practice",
                "supporting_bug_id": None,
                "confidence": 0.40,
                "reason": (
                    "This is a general programming recommendation "
                    "based on the identified exception type, "
                    "not a verified fix for this specific bug."
                )
            })

        # 3. Determine overall status
        if recommendations:
            status = "completed"
        else:
            status = "insufficient_evidence"

        # 4. Return structured results
        return {
            "agent": "Remediation Agent",
            "status": status,
            "root_cause_reference": root_cause,
            "affected_component": component,
            "exception_type": exception_type,
            "recommendations": recommendations,
            "total_recommendations": len(recommendations)
        }
