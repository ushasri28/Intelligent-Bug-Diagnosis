class DuplicateDetectionAgent:

    def __init__(self):
        self.duplicate_threshold = 75
        self.related_threshold = 50

    def analyze(self, historical_bugs=None):

        historical_bugs = historical_bugs or []

        matches = []

        # Sort historical bugs by similarity
        ranked_bugs = sorted(
            historical_bugs,
            key=lambda bug: float(bug.get("similarity", 0)),
            reverse=True
        )

        for bug in ranked_bugs:

            similarity = float(
                bug.get("similarity", 0)
            )

            if similarity < self.related_threshold:
                continue

            if similarity >= self.duplicate_threshold:
                status = "Duplicate"
                explanation = (
                    "This bug has high semantic similarity "
                    "to an existing historical defect."
                )

            else:
                status = "Related"
                explanation = (
                    "This bug shares some characteristics "
                    "with an existing historical defect."
                )

            matches.append({
                "bug_id": bug.get("bug_id", "Unknown"),
                "status": status,
                "similarity": round(similarity, 2),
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
                "explanation": explanation
            })

        # Determine overall duplicate status
        if not matches:
            overall_status = "New / Unmatched"

        elif matches[0]["similarity"] >= self.duplicate_threshold:
            overall_status = "Likely Duplicate"

        else:
            overall_status = "Related Issue"

        return {
            "agent": "Duplicate Detection Agent",
            "status": "completed",
            "duplicate_status": overall_status,
            "matching_bugs": matches[:5],
            "total_matches": len(matches),
            "thresholds": {
                "duplicate": self.duplicate_threshold,
                "related": self.related_threshold
            }
        }
