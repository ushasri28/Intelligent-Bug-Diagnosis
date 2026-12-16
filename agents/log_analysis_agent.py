
import re
import ast


class LogAnalysisAgent:

    def detect_source_error(self, source_code):

        try:
            tree = ast.parse(source_code)
        except (SyntaxError, ValueError):
            return None

        lines = source_code.splitlines()

        # Collect top-level list assignments
        list_assignments = {}

        for statement in tree.body:

            if not isinstance(statement, ast.Assign):
                continue

            if not isinstance(statement.value, ast.List):
                continue

            for target in statement.targets:

                if isinstance(target, ast.Name):
                    list_assignments[target.id] = len(
                        statement.value.elts
                    )

        # Inspect functions
        for node in ast.walk(tree):

            if not isinstance(
                node,
                (ast.FunctionDef, ast.AsyncFunctionDef)
            ):
                continue

            parameters = [arg.arg for arg in node.args.args]

            for child in ast.walk(node):

                # ZERO DIVISION ERROR DETECTION
                if isinstance(child, ast.BinOp) and isinstance(
                    child.op, ast.Div
                ):

                    denominator = child.right

                    if (
                        isinstance(denominator, ast.Constant)
                        and denominator.value == 0
                    ):
                        return self.make_result(
                            "ZeroDivisionError",
                            node,
                            child,
                            lines,
                            "The code attempts to divide by zero."
                        )

                    for call in ast.walk(tree):

                        if (
                            not isinstance(call, ast.Call)
                            or not isinstance(call.func, ast.Name)
                            or call.func.id != node.name
                        ):
                            continue

                        values = {}

                        for index, parameter in enumerate(parameters):

                            if index < len(call.args):
                                values[parameter] = call.args[index]

                        for keyword in call.keywords:

                            if keyword.arg in parameters:
                                values[keyword.arg] = keyword.value

                        if isinstance(denominator, ast.Name):

                            value = values.get(denominator.id)

                            if (
                                isinstance(value, ast.Constant)
                                and value.value == 0
                            ):
                                return self.make_result(
                                    "ZeroDivisionError",
                                    node,
                                    child,
                                    lines,
                                    f"The function parameter '{denominator.id}' receives zero when the function is called."
                                )

                    if (
                        isinstance(denominator, ast.Call)
                        and isinstance(denominator.func, ast.Name)
                        and denominator.func.id == "len"
                        and denominator.args
                        and isinstance(denominator.args[0], ast.Name)
                    ):

                        parameter = denominator.args[0].id

                        if parameter in parameters:

                            for call in ast.walk(tree):

                                if (
                                    not isinstance(call, ast.Call)
                                    or not isinstance(call.func, ast.Name)
                                    or call.func.id != node.name
                                ):
                                    continue

                                index = parameters.index(parameter)

                                if index >= len(call.args):
                                    continue

                                argument = call.args[index]

                                if (
                                    isinstance(argument, ast.List)
                                    and len(argument.elts) == 0
                                ):
                                    return self.make_result(
                                        "ZeroDivisionError",
                                        node,
                                        child,
                                        lines,
                                        "An empty list is passed to a function that divides by its length."
                                    )

                # TYPE ERROR DETECTION
                if (
                    isinstance(child, ast.BinOp)
                    and isinstance(
                        child.op,
                        (ast.Add, ast.Sub, ast.Mult, ast.Div)
                    )
                ):

                    for call in ast.walk(tree):

                        if (
                            not isinstance(call, ast.Call)
                            or not isinstance(call.func, ast.Name)
                            or call.func.id != node.name
                        ):
                            continue

                        values = {}

                        for index, parameter in enumerate(parameters):

                            if index < len(call.args):
                                values[parameter] = call.args[index]

                        for keyword in call.keywords:

                            if keyword.arg in parameters:
                                values[keyword.arg] = keyword.value

                        def get_value_type(expression):

                            if isinstance(expression, ast.Constant):
                                return type(expression.value)

                            if isinstance(expression, ast.Name):

                                value = values.get(expression.id)

                                if isinstance(value, ast.Constant):
                                    return type(value.value)

                            return None

                        left_type = get_value_type(child.left)
                        right_type = get_value_type(child.right)

                        incompatible = False

                        if (
                            left_type is not None
                            and right_type is not None
                        ):

                            if isinstance(child.op, ast.Add):

                                incompatible = (
                                    left_type != right_type
                                    and not (
                                        left_type in (int, float)
                                        and right_type in (int, float)
                                    )
                                )

                            elif isinstance(
                                child.op,
                                (ast.Sub, ast.Mult, ast.Div)
                            ):

                                incompatible = (
                                    left_type not in (int, float)
                                    or right_type not in (int, float)
                                )

                        if incompatible:

                            return self.make_result(
                                "TypeError",
                                node,
                                child,
                                lines,
                                (
                                    "Incompatible data types in operation: "
                                    f"{left_type.__name__} and "
                                    f"{right_type.__name__}."
                                )
                            )

                # VALUE ERROR DETECTION
                if (
                    isinstance(child, ast.Call)
                    and isinstance(child.func, ast.Name)
                    and child.func.id in ("int", "float")
                    and child.args
                ):

                    argument = child.args[0]

                    if isinstance(argument, ast.Constant):

                        invalid_value = False

                        try:
                            if child.func.id == "int":
                                int(argument.value)
                            else:
                                float(argument.value)

                        except (ValueError, TypeError, OverflowError):
                            invalid_value = True

                        if invalid_value:

                            return self.make_result(
                                "ValueError",
                                node,
                                child,
                                lines,
                                (
                                    f"The value '{argument.value}' cannot "
                                    f"be converted using {child.func.id}()."
                                )
                            )

                    elif isinstance(argument, ast.Name):

                        for call in ast.walk(tree):

                            if (
                                not isinstance(call, ast.Call)
                                or not isinstance(call.func, ast.Name)
                                or call.func.id != node.name
                            ):
                                continue

                            values = {}

                            for index, parameter in enumerate(parameters):

                                if index < len(call.args):
                                    values[parameter] = call.args[index]

                            for keyword in call.keywords:

                                if keyword.arg in parameters:
                                    values[keyword.arg] = keyword.value

                            value = values.get(argument.id)

                            if (
                                isinstance(value, ast.Constant)
                                and isinstance(value.value, str)
                            ):

                                invalid_value = False

                                try:
                                    if child.func.id == "int":
                                        int(value.value)
                                    else:
                                        float(value.value)

                                except (ValueError, TypeError, OverflowError):
                                    invalid_value = True

                                if invalid_value:

                                    return self.make_result(
                                        "ValueError",
                                        node,
                                        child,
                                        lines,
                                        (
                                            f"The function parameter "
                                            f"'{argument.id}' receives "
                                            f"'{value.value}', which cannot "
                                            f"be converted using "
                                            f"{child.func.id}()."
                                        )
                                    )

                # INDEX ERROR DETECTION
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

                    for call in ast.walk(tree):

                        if (
                            not isinstance(call, ast.Call)
                            or not isinstance(call.func, ast.Name)
                            or call.func.id != node.name
                        ):
                            continue

                        parameter_index = parameters.index(parameter)

                        if parameter_index < len(call.args):
                            argument = call.args[parameter_index]

                        else:
                            argument = None

                            for keyword in call.keywords:

                                if keyword.arg == parameter:
                                    argument = keyword.value
                                    break

                            if argument is None:
                                continue

                        if isinstance(argument, ast.List):
                            length = len(argument.elts)

                        elif isinstance(argument, ast.Name):
                            length = list_assignments.get(argument.id)

                            if length is None:
                                continue

                        else:
                            continue

                        if index >= length or index < -length:

                            return self.make_result(
                                "IndexError",
                                node,
                                child,
                                lines,
                                "The function accesses an index outside the valid list range."
                            )

        return None

    def make_result(
        self,
        exception_type,
        function,
        statement,
        lines,
        message
    ):

        return {
            "exception_type": exception_type,
            "error_message": message,
            "failure_point": {
                "line": statement.lineno,
                "method": function.name
            },
            "code_path": [
                lines[statement.lineno - 1].strip()
            ],
            "confidence": 0.90
        }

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

        # Inspect source code first
        if source_code and source_code.strip():

            source_result = self.detect_source_error(source_code)

            if source_result:
                return source_result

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

        error_message = analysis_text.strip().splitlines()[-1].strip()

        # FILE NOT FOUND ERROR DETECTION
        if (
            exception_type == "FileNotFoundError"
            and source_code
            and source_code.strip()
        ):

            try:
                tree = ast.parse(source_code)
                source_lines = source_code.splitlines()

                for node in ast.walk(tree):

                    if not isinstance(
                        node,
                        (ast.FunctionDef, ast.AsyncFunctionDef)
                    ):
                        continue

                    for child in ast.walk(node):

                        if (
                            isinstance(child, ast.Call)
                            and isinstance(child.func, ast.Name)
                            and child.func.id == "open"
                        ):

                            return {
                                "exception_type": "FileNotFoundError",
                                "error_message": error_message,
                                "failure_point": {
                                    "line": child.lineno,
                                    "method": node.name
                                },
                                "code_path": [
                                    source_lines[child.lineno - 1].strip()
                                ],
                                "confidence": 0.90
                            }

            except (SyntaxError, ValueError):
                pass

        # TRACEBACK LOCATION EXTRACTION
        lines = analysis_text.strip().splitlines()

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
                    "method": (
                        match[2]
                        if len(match) > 2 and match[2]
                        else "Unknown"
                    )
                }

                break

        code_path = []

        for line in lines:

            if "File " in line and "line " in line:
                code_path.append(line.strip())

            elif re.search(r"\bat\b.*\(", line):
                code_path.append(line.strip())

        confidence = (
            0.90 if exception_type != "Unknown"
            else 0.40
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
