
import ast


class RootCauseAgent:

    def __init__(self):
        self.minimum_similarity = 60
        self.minimum_confidence = 0.30

    def find_zero_division_cause(self, source_code):

        if not source_code:
            return None

        try:
            tree = ast.parse(source_code)
        except (SyntaxError, ValueError):
            return None

        functions = {
            node.name: node
            for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }

        calls = [
            node for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
        ]

        for function_name, function in functions.items():

            matching_calls = [
                call for call in calls
                if call.func.id == function_name
            ]

            for call in matching_calls:

                parameter_values = {}

                for index, argument in enumerate(call.args):
                    if index < len(function.args.args):
                        parameter_values[
                            function.args.args[index].arg
                        ] = argument

                for keyword in call.keywords:
                    if keyword.arg:
                        parameter_values[keyword.arg] = keyword.value

                for node in ast.walk(function):

                    if not isinstance(node, ast.BinOp):
                        continue

                    if not isinstance(node.op, (ast.Div, ast.FloorDiv)):
                        continue

                    denominator = node.right

                    if (
                        isinstance(denominator, ast.Constant)
                        and denominator.value == 0
                    ):
                        return (
                            f"The denominator is explicitly zero "
                            f"in the division at line {node.lineno}."
                        )

                    if isinstance(denominator, ast.Name):

                        parameter = denominator.id
                        argument = parameter_values.get(parameter)

                        if (
                            isinstance(argument, ast.Constant)
                            and argument.value == 0
                        ):
                            return (
                                f"The function parameter '{parameter}' "
                                f"receives zero when the function is called. "
                                f"This causes division by zero at "
                                f"line {node.lineno}."
                            )

                        for statement in ast.walk(function):

                            if not isinstance(statement, ast.Assign):
                                continue

                            assigned = any(
                                isinstance(target, ast.Name)
                                and target.id == parameter
                                for target in statement.targets
                            )

                            if (
                                assigned
                                and isinstance(statement.value, ast.Constant)
                                and statement.value.value == 0
                            ):
                                return (
                                    f"The denominator variable '{parameter}' "
                                    f"is assigned zero before division."
                                )

                    if (
                        isinstance(denominator, ast.Call)
                        and isinstance(denominator.func, ast.Name)
                        and denominator.func.id == "len"
                    ):
                        return (
                            "The denominator uses the length of a collection. "
                            "If that collection is empty, its length is zero."
                        )

        for node in ast.walk(tree):

            if not isinstance(node, ast.BinOp):
                continue

            if not isinstance(node.op, (ast.Div, ast.FloorDiv)):
                continue

            if (
                isinstance(node.right, ast.Constant)
                and node.right.value == 0
            ):
                return (
                    f"The denominator is explicitly zero "
                    f"at line {node.lineno}."
                )

        return None

    def find_value_error_cause(self, source_code):

        if not source_code:
            return None

        try:
            tree = ast.parse(source_code)
        except (SyntaxError, ValueError):
            return None

        functions = {
            node.name: node
            for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }

        calls = [
            node for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
        ]

        for function_name, function in functions.items():

            matching_calls = [
                call for call in calls
                if call.func.id == function_name
            ]

            for call in matching_calls:

                parameter_values = {}

                for index, argument in enumerate(call.args):

                    if index < len(function.args.args):
                        parameter_values[
                            function.args.args[index].arg
                        ] = argument

                for keyword in call.keywords:

                    if keyword.arg:
                        parameter_values[keyword.arg] = keyword.value

                for node in ast.walk(function):

                    if not isinstance(node, ast.Call):
                        continue

                    if not isinstance(node.func, ast.Name):
                        continue

                    conversion = node.func.id

                    if conversion not in ("int", "float"):
                        continue

                    if not node.args:
                        continue

                    argument = node.args[0]

                    value = None

                    if isinstance(argument, ast.Constant):
                        value = argument.value

                    elif isinstance(argument, ast.Name):

                        supplied_argument = parameter_values.get(
                            argument.id
                        )

                        if isinstance(supplied_argument, ast.Constant):
                            value = supplied_argument.value

                    if value is None:
                        continue

                    try:

                        if conversion == "int":
                            int(value)
                        else:
                            float(value)

                    except (ValueError, TypeError, OverflowError):

                        return (
                            f"The value '{value}' is passed to "
                            f"{conversion}(), but it cannot be converted "
                            f"into the required numeric format. "
                            f"This causes a ValueError at line "
                            f"{node.lineno}."
                        )

        return None

    def analyze(self, bug_context, historical_bugs=None):

        historical_bugs = historical_bugs or []

        triage = bug_context.get("triage_analysis", {})
        log = bug_context.get("log_analysis", {})

        exception_type = log.get("exception_type", "Unknown")
        failure_point = log.get("failure_point", {})
        code_path = log.get("code_path", [])

        component = triage.get("affected_component", "Unknown")

        source_code = (
            bug_context.get("source_code")
            or bug_context.get("file_content")
            or ""
        )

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
                "exception_type": bug.get("exception_type", "Unknown"),
                "root_cause": bug.get("root_cause", "Not available"),
                "resolution": bug.get("resolution", "Not available"),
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

        # ZERO DIVISION ERROR

        if exception_type == "ZeroDivisionError":

            zero_cause = self.find_zero_division_cause(source_code)

            if zero_cause:

                hypothesis = zero_cause
                confidence = 0.90

                reasoning.append(
                    "ZeroDivisionError was identified by the Log Analysis Agent."
                )

                reasoning.append(
                    "The submitted source code was inspected using Python AST."
                )

            else:

                hypothesis = (
                    "The program attempts to divide a value by zero. "
                    "The exact cause could not be confirmed from source code."
                )

                confidence = 0.65

                reasoning.append(
                    "The exact zero-valued denominator could not be established."
                )

        # VALUE ERROR

        elif exception_type == "ValueError":

            value_cause = self.find_value_error_cause(source_code)

            if value_cause:

                hypothesis = value_cause
                confidence = 0.90

                reasoning.append(
                    "ValueError was identified by the Log Analysis Agent."
                )

                reasoning.append(
                    "The source code was inspected to identify an invalid conversion."
                )

            else:

                hypothesis = (
                    "The program received a value that is not valid "
                    "for the requested operation or conversion."
                )

                confidence = 0.65

                reasoning.append(
                    "ValueError was identified, but the exact invalid "
                    "input could not be confirmed."
                )

        # TYPE ERROR

        elif exception_type == "TypeError":

            hypothesis = (
                "The program is performing an operation using "
                "incompatible data types."
            )

            confidence = 0.80

            reasoning.append(
                "TypeError was identified by the Log Analysis Agent."
            )

            if source_code:

                try:
                    tree = ast.parse(source_code)

                    for node in ast.walk(tree):

                        if not isinstance(node, ast.BinOp):
                            continue

                        if (
                            isinstance(node.left, ast.Constant)
                            and isinstance(node.right, ast.Constant)
                        ):

                            left_type = type(node.left.value).__name__
                            right_type = type(node.right.value).__name__

                            if left_type != right_type:

                                hypothesis = (
                                    f"The source code combines incompatible "
                                    f"data types: {left_type} and {right_type}. "
                                    f"This can cause a TypeError."
                                )

                                reasoning.append(
                                    f"The operation combines {left_type} "
                                    f"and {right_type} values."
                                )
                                break

                except (SyntaxError, ValueError):
                    reasoning.append(
                        "Source code could not be parsed for static analysis."
                    )

        # OTHER EXCEPTIONS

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

        # HISTORICAL FALLBACK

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
                "Insufficient information to determine the root cause."
            )

        # HISTORICAL EVIDENCE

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
                and str(best_match["exception_type"]).lower()
                == str(exception_type).lower()
            ):

                reasoning.append(
                    "The exception type also matches the historical record."
                )

                confidence = min(confidence + 0.05, 0.90)

        # CURRENT FINDINGS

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

        # FINAL STATUS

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
