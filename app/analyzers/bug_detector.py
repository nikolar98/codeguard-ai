
import ast


def detect_bare_except(file_name):
    with open(file_name, "r", encoding="utf-8") as file:
        code = file.read()

    tree = ast.parse(code)
    bugs = []

    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler):
            if node.type is None:
                bugs.append({
                    "line": node.lineno,
                    "type": "bare_except",
                    "severity": "MEDIUM",
                    "message": "Avoid using bare except clauses."
                })

    return bugs

def detect_mutable_defaults(file_name):
    with open(file_name, "r", encoding="utf-8") as file:
        code = file.read()

    tree = ast.parse(code)
    bugs = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            defaults = node.args.defaults + [
                default
                for default in node.args.kw_defaults
                if default is not None
            ]

            for default in defaults:
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    bugs.append({
                        "line": default.lineno,
                        "type": "mutable_default",
                        "severity": "HIGH",
                        "message": "Avoid using mutable default arguments."
                    })

    return bugs



def detect_none_comparison(file_name):
    with open(file_name, "r", encoding="utf-8") as file:
        code = file.read()

    tree = ast.parse(code)
    bugs = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            for operator, comparator in zip(
                node.ops, node.comparators
            ):
                if isinstance(comparator, ast.Constant):
                    if comparator.value is None:
                        if isinstance(operator, (ast.Eq, ast.NotEq)):
                            bugs.append({
                                "line": node.lineno,
                                "type": "none_comparison",
                                "severity": "LOW",
                                "message": (
                                    "Use 'is None' or 'is not None' "
                                    "instead of == or !=."
                                )
                            })

    return bugs



def detect_unused_variables(file_path):
    import ast

    with open(file_path, "r", encoding="utf-8") as file:
        source = file.read()

    tree = ast.parse(source)
    issues = []

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue

        # Analyze assignments within this function only.
        # Nested functions and classes have separate scopes.
        assigned = {}
        used = set()

        class VariableVisitor(ast.NodeVisitor):
            def visit_FunctionDef(self, inner_node):
                if inner_node is node:
                    self.generic_visit(inner_node)

            def visit_AsyncFunctionDef(self, inner_node):
                if inner_node is node:
                    self.generic_visit(inner_node)

            def visit_ClassDef(self, inner_node):
                pass

            def visit_Name(self, name_node):
                if isinstance(name_node.ctx, ast.Store):
                    assigned.setdefault(
                        name_node.id,
                        name_node.lineno
                    )
                elif isinstance(name_node.ctx, ast.Load):
                    used.add(name_node.id)

        VariableVisitor().visit(node)

        for name, line in assigned.items():
            if name not in used and not name.startswith("_"):
                issues.append({
                    "line": line,
                    "type": "unused_variable",
                    "severity": "LOW",
                    "message": (
                        f"Variable '{name}' is assigned "
                        f"but never used."
                    )
                })

    return issues


def detect_print_statements(file_path):
    import ast

    with open(file_path, "r", encoding="utf-8") as file:
        source = file.read()

    tree = ast.parse(source)
    issues = []

    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "print"
        ):
            issues.append({
                "line": node.lineno,
                "type": "print_statement",
                "severity": "LOW",
                "message": (
                    "Print statement detected. "
                    "Consider using logging instead."
                )
            })

    return sorted(issues, key=lambda issue: issue["line"])



def detect_empty_except(file_path):
    import ast

    with open(file_path, "r", encoding="utf-8") as file:
        source = file.read()

    tree = ast.parse(source)
    issues = []

    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler):
            if all(isinstance(stmt, ast.Pass) for stmt in node.body):
                issues.append({
                    "line": node.lineno,
                    "type": "empty_except",
                    "severity": "MEDIUM",
                    "message": (
                        "Empty exception handler detected. "
                        "Consider handling or logging the exception."
                    )
                })

    return issues



def detect_mutable_class_attributes(file_path):
    import ast

    with open(file_path, "r", encoding="utf-8") as file:
        source = file.read()

    tree = ast.parse(source)
    issues = []

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            for stmt in node.body:
                if isinstance(stmt, (ast.Assign, ast.AnnAssign)):
                    if isinstance(
                        stmt.value,
                        (ast.List, ast.Dict, ast.Set)
                    ):
                        issues.append({
                            "line": stmt.lineno,
                            "type": "mutable_class_attribute",
                            "severity": "MEDIUM",
                            "message": (
                                f"Mutable class attribute detected "
                                f"in class '{node.name}'. "
                                "Consider using an instance attribute."
                            )
                        })

    return issues


def detect_wildcard_imports(file_path):
    import ast

    with open(file_path, "r", encoding="utf-8") as file:
        tree = ast.parse(file.read())

    issues = []

    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name == "*":
                    issues.append({
                        "line": node.lineno,
                        "type": "wildcard_import",
                        "severity": "LOW",
                        "message": "Avoid wildcard imports."
                    })

    return issues

def detect_unreachable_code(file_path):
    import ast

    with open(file_path, "r", encoding="utf-8") as file:
        tree = ast.parse(file.read())

    issues = []

    for node in ast.walk(tree):
        for _, statements in ast.iter_fields(node):
            if not isinstance(statements, list):
                continue

            terminated = False

            for stmt in statements:
                if not isinstance(stmt, ast.stmt):
                    continue

                if terminated:
                    issues.append({
                        "line": stmt.lineno,
                        "type": "unreachable_code",
                        "severity": "MEDIUM",
                        "message": "Unreachable code detected."
                    })

                if isinstance(stmt, (ast.Return, ast.Raise,
                                     ast.Break, ast.Continue)):
                    terminated = True

    return issues

def detect_duplicate_dict_keys(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        tree = ast.parse(file.read())

    issues = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            seen_keys = set()

            for key in node.keys:
                if not isinstance(key, ast.Constant):
                    continue

                if key.value in seen_keys:
                    issues.append({
                        "line": key.lineno,
                        "type": "duplicate_dict_key",
                        "severity": "MEDIUM",
                        "message": (
                            f"Duplicate dictionary key "
                            f"'{key.value}' detected."
                        )
                    })

                seen_keys.add(key.value)

    return issues