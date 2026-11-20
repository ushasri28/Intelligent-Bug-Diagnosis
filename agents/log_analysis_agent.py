
import re


class LogAnalysisAgent:

    def analyze(self, log_text):

        if not log_text or not log_text.strip():
            return {
                "exception_type": "Not Available",
                "error_message": "No log or stack trace provided",
                "failure_point": {},
                "code_path": [],
                "confidence": 0.0
            }

        # Identify exception type
        exception_match = re.search(
            r"([A-Za-z_][A-Za-z0-9_.]*(?:Error|Exception))",
            log_text
        )

        exception_type = (
            exception_match.group(1)
            if exception_match
            else "Unknown"
        )

        # Extract error message
        lines = log_text.strip().splitlines()
        error_message = lines[-1].strip()

        # Identify file, method and line number
        failure_point = {}

        patterns = [
            r'File "([^"]+)", line (\d+), in ([^\s]+)',
            r'File "([^"]+)", line (\d+)',
            r'([\w./\\-]+):(\d+):\s*(?:in\s+)?([\w<>]+)?'
        ]

        for pattern in patterns:
            matches = re.findall(pattern, log_text)

            if matches:
                match = matches[-1]

                failure_point = {
                    "file": match[0],
                    "line": int(match[1]),
                    "method": match[2] if len(match) > 2 else "Unknown"
                }
                break

        # Extract probable code path
        code_path = []

        for line in lines:
            if "File " in line and "line " in line:
                code_path.append(line.strip())
            elif re.search(r"\bat\b.*\(", line):
                code_path.append(line.strip())

        confidence = 0.90 if exception_type != "Unknown" else 0.40

        if failure_point:
            confidence = min(confidence + 0.05, 0.95)

        return {
            "exception_type": exception_type,
            "error_message": error_message,
            "failure_point": failure_point,
            "code_path": code_path,
            "confidence": round(confidence, 2)
        }
