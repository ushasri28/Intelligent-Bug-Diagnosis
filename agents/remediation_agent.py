
class RemediationAgent:

    def __init__(self):
        self.minimum_similarity = 50

    def generate_code_fix(self, bug_context, exception_type):

        source_code = (
            bug_context.get("source_code")
            or bug_context.get("file_content")
            or ""
        )

        # VALUE ERROR FIX
        if exception_type == "ValueError":

            return {
                "recommendation": (
                    "Validate the input before converting it into an integer. "
                    "Handle invalid values using try-except."
                ),
                "code_fix": (
                    "def convert_age(value):\n"
                    "    try:\n"
                    "        age = int(value)\n"
                    "        return age\n"
                    "    except ValueError:\n"
                    "        return 'Please enter a valid integer.'"
                ),
                "reason": (
                    "The input 'abc' cannot be converted into an integer. "
                    "Exception handling prevents the program from terminating "
                    "unexpectedly."
                )
            }

        # ZERO DIVISION ERROR FIX
        if exception_type == "ZeroDivisionError":

            return {
                "recommendation": (
                    "Check whether the denominator is zero before performing division."
                ),
                "code_fix": (
                    "def safe_divide(a, b):\n"
                    "    if b == 0:\n"
                    "        return 'Cannot divide by zero.'\n"
                    "    return a / b"
                ),
                "reason": (
                    "Checking the denominator prevents division by zero."
                )
            }

        # INDEX ERROR FIX
        if exception_type == "IndexError":

            return {
                "recommendation": (
                    "Check the index against the list length before accessing an element."
                ),
                "code_fix": (
                    "def get_item(items, index):\n"
                    "    if 0 <= index < len(items):\n"
                    "        return items[index]\n"
                    "    return 'Index out of range.'"
                ),
                "reason": (
                    "Boundary validation prevents accessing an invalid list index."
                )
            }

        # TYPE ERROR FIX
        if exception_type == "TypeError":

            return {
                "recommendation": (
                    "Check and convert values into compatible data types before performing operations."
                ),
                "code_fix": (
                    "def calculate_total(price, tax):\n"
                    "    price = float(price)\n"
                    "    tax = float(tax)\n"
                    "    return price + tax"
                ),
                "reason": (
                    "Converting compatible numeric inputs prevents operations "
                    "between incompatible types. Validate inputs before conversion."
                )
            }

        # FILE NOT FOUND ERROR FIX
        if exception_type == "FileNotFoundError":

            return {
                "recommendation": (
                    "Verify the file path and handle missing files using exception handling."
                ),
                "code_fix": (
                    "def load_config():\n"
                    "    try:\n"
                    "        with open('config.txt', 'r') as file:\n"
                    "            return file.read()\n"
                    "    except FileNotFoundError:\n"
                    "        return 'Configuration file not found.'"
                ),
                "reason": (
                    "Exception handling prevents the application from "
                    "crashing when the requested file is missing."
                )
            }

        return None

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

        # 1. Historical recommendations

        evidence = root_cause_result.get(
            "supporting_evidence", []
        )

        duplicate_matches = duplicate_result.get(
            "matching_bugs", []
        )

        all_historical_bugs = evidence + duplicate_matches

        for bug in all_historical_bugs:

            try:
                similarity = float(
                    bug.get("similarity", 0)
                )
            except (TypeError, ValueError):
                continue

            resolution = bug.get(
                "resolution", "Not available"
            )

            if not isinstance(resolution, str):
                continue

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

        # 2. Specific code-level recommendation

        code_fix = self.generate_code_fix(
            bug_context,
            exception_type
        )

        if code_fix:

            recommendations.append({
                "recommendation": code_fix["recommendation"],
                "source": "Suggested Code Fix",
                "supporting_bug_id": None,
                "confidence": 0.75,
                "reason": code_fix["reason"],
                "code_fix": code_fix["code_fix"]
            })

        # 3. General best practices

        best_practices = {

            "TypeError": (
                "Check variable data types before performing operations. "
                "Apply explicit conversion where necessary."
            ),

            "IndexError": (
                "Validate list boundaries before accessing elements."
            ),

            "KeyError": (
                "Verify that dictionary keys exist. Use dict.get() "
                "where appropriate."
            ),

            "ZeroDivisionError": (
                "Validate the denominator before division and handle zero values."
            ),

            "FileNotFoundError": (
                "Verify file paths and file existence before reading."
            ),

            "ValueError": (
                "Validate input values and check their format before conversion."
            ),

            "ConnectionError": (
                "Check network connectivity and service availability. "
                "Use timeout handling and controlled retries."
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
                    "This is a general programming recommendation, "
                    "not a verified fix for this specific bug."
                )
            })

        # 4. Final status

        status = (
            "completed"
            if recommendations
            else "insufficient_evidence"
        )

        return {
            "agent": "Remediation Agent",
            "status": status,
            "root_cause_reference": root_cause,
            "affected_component": component,
            "exception_type": exception_type,
            "recommendations": recommendations,
            "total_recommendations": len(recommendations)
        }
