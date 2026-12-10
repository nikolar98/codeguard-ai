def print_file_statistics(result):
    print("File:", result["file"])
    print("Total lines:", result["total_lines"])
    print("Empty lines:", result["empty_lines"])
    print("Comment lines:", result["comment_lines"])
    print("Code lines:", result["code_lines"])


def print_syntax_error(syntax_error):
    print("Syntax Error detected!")
    print("Line:", syntax_error["line"])
    print("Message:", syntax_error["message"])
    print("Code Quality Score: N/A (Syntax Error)")


def print_structures(structures):
    print("Functions:", len(structures["functions"]))
    print("Classes:", len(structures["classes"]))
    print("Function names:", structures["functions"])
    print("Class names:", structures["classes"])


def print_long_functions(long_functions):
    print("Long functions:", len(long_functions))

    for issue in long_functions:
        print(
            f"  Warning: Function '{issue['name']}' "
            f"has {issue['length']} lines "
            f"(starts at line {issue['start_line']})"
        )


def print_complexity(complexity_results):
    print("Complexity Analysis:")

    for result in complexity_results:
        print(
            f"  Function '{result['function']}': "
            f"Complexity {result['complexity']}"
        )

        if result["complexity"] > 5:
            print("    Warning: High function complexity!")


def print_potential_bugs(bugs):
    print("Potential bugs:", len(bugs))

    for bug in bugs:
        print(
            f"  [{bug['severity']}] "
            f"Line {bug['line']}: "
            f"{bug['message']}"
        )


def print_quality_score(quality):
    print(
        f"Code Quality Score: "
        f"{quality['score']}/100 "
        f"({quality['rating']})"
    )


def print_long_lines(long_lines):
    print("Long lines:", len(long_lines))

    for issue in long_lines:
        print(
            f"  Warning: Line {issue['line']} "
            f"has {issue['length']} characters"
        )


def print_duplicates(duplicates):
    print("Duplicate code blocks:", len(duplicates))

    for duplicate in duplicates:
        print(
            f"  Warning: Lines "
            f"{duplicate['first_occurrence']} and "
            f"{duplicate['duplicate_occurrence']} "
            f"contain {duplicate['lines']} repeated lines"
        )


def print_file_report(file_report):
    print_file_statistics(file_report["statistics"])

    if file_report["syntax_error"] is not None:
        print_syntax_error(file_report["syntax_error"])

    else:
        print_structures(file_report["structures"])
        print_long_functions(file_report["long_functions"])
        print_complexity(file_report["complexity"])
        print_potential_bugs(file_report["potential_bugs"])
        print_quality_score(file_report["quality_score"])

    print_long_lines(file_report["long_lines"])
    print_duplicates(file_report["duplicates"])

    print("---------------------------")


def print_project_summary(report):
    print("Total Python files:", report["total_files"])
    print("Total project lines:", report["total_lines"])
    print("Total potential bugs:", report["total_bugs"])

    average = report["average_quality_score"]

    if average is not None:
        print(f"Average Code Quality Score: {average}/100")
    else:
        print("Average Code Quality Score: N/A")