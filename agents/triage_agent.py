import re


class TriageAgent:

    def __init__(self):

        # Severity keyword weights
        self.severity_rules = {

            "Critical": {
                "system crash": 5,
                "server down": 5,
                "data loss": 5,
                "database corruption": 5,
                "security breach": 5,
                "unauthorized access": 5,
                "complete system failure": 5,
                "production outage": 5
            },

            "High": {
                "connection refused": 4,
                "service unavailable": 4,
                "authentication failed": 4,
                "database error": 4,
                "memory error": 4,
                "timeout": 3,
                "deadlock": 4,
                "application crashes": 4,
                "build failure": 3,
                "functionality broken": 4,
                "cannot start": 4,
                "regression": 3,
                "crashes": 4,
                "failed to start": 4,
                "does not work": 3
            },

            "Medium": {
                "typeerror": 3,
                "valueerror": 3,
                "indexerror": 3,
                "keyerror": 3,
                "attributeerror": 3,
                "null pointer": 3,
                "invalid input": 2,
                "incorrect result": 2,
                "unexpected behavior": 2,
                "performance issue": 2,
                "incorrect": 2,
                "throws": 2,
                "fails": 2,
                "skips": 2,
                "not working": 2
            },

            "Low": {
                "warning": 2,
                "deprecated": 3,
                "enhancement": 3,
                "documentation": 3,
                "documentation issue": 3,
                "formatting issue": 3,
                "minor display issue": 3,
                "user interface improvement": 3,
                "feature request": 3,
                "new feature": 3,
                "code formatting": 3,
                "test documentation": 3,
                "manual test": 2,
                "configuration option": 2
            }
        }

        # Independent priority rules
        self.priority_rules = {

            "P1": [
                "production outage",
                "system crash",
                "server down",
                "data loss",
                "security breach",
                "database corruption",
                "complete system failure"
            ],

            "P2": [
                "service unavailable",
                "connection refused",
                "authentication failed",
                "database error",
                "application crashes",
                "build failure",
                "functionality broken",
                "cannot start",
                "deadlock",
                "regression",
                "crashes",
                "failed to start",
                "numberformatexception",
                "nullpointerexception",
                "arrayindexoutofboundsexception",
                "classnotfoundexception",
                "throws exception",
                "fails to",
                "failed to",
                "does not work",
                "not working",
                "incorrect result",
                "skips rows",
                "cannot create",
                "cannot load",
                "cannot read",
                "cannot write",
            "locks up",
            ],

            "P3": [
                "typeerror",
                "valueerror",
                "indexerror",
                "keyerror",
                "attributeerror",
                "invalid input",
                "incorrect result",
                "unexpected behavior",
                "performance issue"
            ],

            "P4": [
                "warning",
                "deprecated",
                "enhancement",
                "documentation",
                "formatting issue",
                "minor display issue",
                "feature request",
                "user interface improvement",
                "new feature",
                "code formatting",
                "test documentation",
                "manual test",
                "configuration option"
            ]
        }

        # Component identification rules
        self.component_rules = {

            "File Handling": [
                "file upload", "file handling", "file path",
                "filepath", "read file", "read_file",
                "write file", "write_file", "open file",
                "open_file", "file not found",
                "filenotfounderror", "no such file",
                "file does not exist", "file system",
                "directory", "filename", "data.txt",
                "file picker", "download file", "save file",
                "os.path", "file.read", "file.write"
            ],

            "Authentication": [
                "login", "password", "token",
                "authentication", "authorization",
                "access control", "unauthorized",
                "permission denied", "invalid credentials"
            ],

            "Database": [
                "database", "sql", "sqlite", "query",
                "table", "mongodb", "postgresql", "mysql",
                "parquet", "cursor", "db connection",
                "database connection", "select *",
                "insert into", "update table", "dataframe",
                "partition", "rows"
            ],

            "API": [
                "api", "endpoint", "request", "response",
                "http", "rest", "web service",
                "requests.get", "requests.post",
                "connection refused", "service unavailable",
                "status code", "json response", "url"
            ],

            "Frontend": [
                "html", "css", "javascript", "react",
                "streamlit", "button", "interface",
                "display", "browser", "ui", "user interface",
                "web page", "form", "render", "screen layout"
            ],

            "Backend": [
                "python", "function", "logic", "server",
                "exception", "runtime", "application",
                "method", "processing", "internal error"
            ]
        }

    def find_matches(self, text, keywords):

        matches = []

        for keyword in keywords:

            pattern = (
                r"(?<!\w)"
                + re.escape(keyword)
                + r"(?!\w)"
            )

            if re.search(pattern, text, re.IGNORECASE):
                matches.append(keyword)

        return matches

    def classify_severity(self, text):

        text = text.lower()
        scores = {}

        for severity, rules in self.severity_rules.items():

            score = 0

            for keyword, weight in rules.items():

                if keyword in text:
                    score += weight

            scores[severity] = score

        severity_order = {
            "Critical": 4,
            "High": 3,
            "Medium": 2,
            "Low": 1
        }

        best_severity = max(
            scores,
            key=lambda severity: (
                scores[severity],
                severity_order[severity]
            )
        )

        if scores[best_severity] == 0:
            return "Medium", scores

        return best_severity, scores

    def classify_priority(self, text, severity):

        text = text.lower()

        for priority in ["P1", "P2", "P3", "P4"]:

            matches = self.find_matches(
                text,
                self.priority_rules[priority]
            )

            if matches:
                return priority

        fallback = {
            "Critical": "P1",
            "High": "P2",
            "Medium": "P3",
            "Low": "P4"
        }

        return fallback[severity]

    def identify_component(self, text):

        text = text.lower()
        scores = {}

        for component, keywords in self.component_rules.items():

            matches = self.find_matches(text, keywords)

            if matches:
                scores[component] = len(matches)

        if not scores:
            return "Unknown"

        return max(scores, key=scores.get)

    def calculate_confidence(
        self,
        text,
        severity,
        component,
        scores
    ):

        confidence = 0.50

        if scores[severity] > 0:
            confidence += 0.15

        if component != "Unknown":
            confidence += 0.15

        if len(text.split()) > 10:
            confidence += 0.10

        if sum(scores.values()) > 5:
            confidence += 0.05

        return round(min(confidence, 0.95), 2)

    def analyze(
        self,
        error_message="",
        source_code="",
        file_content=""
    ):

        combined_text = " ".join([
            error_message or "",
            source_code or "",
            file_content or ""
        ])

        severity, scores = self.classify_severity(
            combined_text
        )

        priority = self.classify_priority(
            combined_text,
            severity
        )

        component = self.identify_component(
            combined_text
        )

        confidence = self.calculate_confidence(
            combined_text,
            severity,
            component,
            scores
        )

        matched_severity_keywords = [
            keyword
            for keyword in self.severity_rules[severity]
            if keyword in combined_text.lower()
        ]

        reasoning = (
            f"Severity classified as {severity}. "
            f"Priority assigned as {priority}. "
            f"Affected component identified as {component}. "
            f"Detected severity indicators: "
            f"{matched_severity_keywords or 'No specific indicators'}."
        )

        return {
            "severity": severity,
            "priority": priority,
            "affected_component": component,
            "confidence": confidence,
            "reasoning": reasoning
        }
