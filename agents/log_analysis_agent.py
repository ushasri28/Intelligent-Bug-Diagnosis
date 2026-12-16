
import re
import ast


class LogAnalysisAgent:

    def detect_source_error(self, source_code):

        try:
            tree = ast.parse(source_code)
        except (SyntaxError, ValueError):
            return None

        lines = source_code.splitlines()

        for node in ast.walk(tree):

            if not isinstance(node, ast.FunctionDef):
                continue

            parameters = [
                arg.arg for arg in node.args.args
            ]

            for child in ast.walk(node):

                # Detect possible ZeroDivisionError
                if isinstance(child, ast.BinOp):

                    if not isinstance(child.op, ast.Div):
                        continue

                    denominator = child.right

                    if not isinstance(denominator, ast.Call):
                        continue

                    if not isinstance(denominator.func, ast.Name):
                        continue

                    if denominator.func.id != "len":
                        continue

                    if not denominator.args:
                        continue

                    argument = denominator.args[0]

                    if not isinstance(argument, ast.Name):
                        continue

                    parameter = argument.id

                    if parameter not in parameters:
                        continue

                    for call in ast.walk(tree):

                        if not isinstance(call, ast.Call):
                            continue

                        if not isinstance(call.func, ast.Name):
                            continue

                        if call.func.id != node.name:
                            continue

                        for value in call.args:

                            if (
                                isinstance(value, ast.List)
                                and len(value.elts) == 0
                            ):
                                return {
                                    "exception_type": "ZeroDivisionError",
                                    "error_message": (
                                        "Possible division by zero: "
                                        "an empty list is passed to "
                                        "a function that divides by "
                                        "the length of that list."
                                    ),
                                    "failure_point": {
                                        "line": child.lineno,
                                        "method": node.name
                                    },
                                    "code_path": [
                                        lines[child.lineno - 1].strip()
                                    ],
                                    "confidence": 0.85
                                }
                
                # Detect possible IndexError
                if isinstance(child, ast.Subscript):

                    if not isinstance(child.value, ast.Name):
                        continue

                    parameter = child.value.id

                    if parameter not in parameters:
                        continue

                    if not isinstance(child.slice, ast.Constant):
                        continue

                    index = child.slice.value

                    if not isinstance(index, int):
                        continue

                    # Find lists assigned to variables
                    list_assignments = {}

                    for statement in tree.body:

                        if not isinstance(statement, ast.Assign):
                            continue

                        if not isinstance(statement.value, ast.List):
                            continue

                        for target in statement.targets:

                            if isinstance(target, ast.Name):
                                list_assignments[target.id] = (
                                    len(statement.value.elts)
                                )

                    # Find calls to the function
                    for call in ast.walk(tree):

                        if not isinstance(call, ast.Call):
                            continue

                        if not isinstance(call.func, ast.Name):
                            continue

                        if call.func.id != node.name:
                            continue

                        parameter_index = parameters.index(parameter)

                        if parameter_index >= len(call.args):
                            continue

                        argument = call.args[parameter_index]

                        if isinstance(argument, ast.List):
                            list_length = len(argument.elts)

                        elif isinstance(argument, ast.Name):
                            list_length = list_assignments.get(
                                argument.id
                            )

                        else:
                            continue

                        if list_length is None:
                            continue

                        if index >= list_length or index < -list_length:

                            return {
                                "exception_type": "IndexError",
                                "error_message": (
                                    "Possible IndexError: "
                                    "the function accesses an "
                                    "index outside the valid "
                                    "range of the list."
                                ),
                                "failure_point": {
                                    "line": child.lineno,
                                    "method": node.name
                                },
                                "code_path": [
                                    lines[child.lineno - 1].strip()
                                ],
                                "confidence": 0.85
                            }

        return None

    
    def analyze(self, log_text, source_code=None):

        if (
        not (log_text and log_text.strip())
        and not (source_code and source_code.strip())
    ):
            return {
            "exception_type": "Not Available",
            "error_message": "No log or source code provided",
            "failure_point": {},
            "code_path": [],
            "confidence": 0.0
        }

    # Step 1: Analyze actual source code separately.
        # Step 1: Analyze actual source code separately.
        source_result = None

        if source_code and source_code.strip():
            source_result = self.detect_source_error(source_code)

        if source_result:
            return source_result

    # Step 2: Analyze the submitted error message or log.
        analysis_text = log_text or source_code

        exception_match = re.search(
        r"([A-Za-z_][A-Za-z0-9_.]*(?:Error|Exception))",
        analysis_text
    )

        exception_type = (
        exception_match.group(1)
        if exception_match
        else "Unknown"
    )

    # Step 3: Support direct source-code input as well.
        if exception_type == "Unknown":

            source_result = self.detect_source_error(analysis_text)

            if source_result:
                return source_result

        lines = analysis_text.strip().splitlines()
        error_message = lines[-1].strip()

        failure_point = {}

        patterns = [
        r'File "([^"]+)", line (\d+), in ([^\s]+)',
        r'File "([^"]+)", line (\d+)',
        r'([\w./\\-]+):(\d+):\s*(?:in\s+)?([\w<>]+)?'
        ]

        for pattern in patterns:

            matches = re.findall(pattern, analysis_text)

            if matches:
                match = matches[-1]

                failure_point = {
                "file": match[0],
                "line": int(match[1]),
                "method": match[2] if len(match) > 2 else "Unknown"
                }

                break

        code_path = []

        for line in lines:

            if "File " in line and "line " in line:
                code_path.append(line.strip())

            elif re.search(r"\bat\b.*\(", line):
                code_path.append(line.strip())

        confidence = (
        0.90 if exception_type != "Unknown" else 0.40
        )

        if failure_point:
            confidence = min(confidence + 0.05, 0.95)

        return {
        "exception_type": exception_type,
        "error_message": error_message,
        "failure_point": failure_point,
        "code_path": code_path,
        "confidence": round(confidence, 2)
    }
