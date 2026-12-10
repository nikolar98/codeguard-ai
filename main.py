import argparse

from pathlib import Path

from app.config import (
    DETECTION_RULES,
    EXCLUDED_DIRECTORIES,
    EXCLUDED_FILES
)

from app.analyzers.bug_detector import (
    detect_bare_except,
    detect_mutable_defaults,
    detect_none_comparison,
    detect_unused_variables,
    detect_print_statements,
    detect_empty_except,
    detect_mutable_class_attributes,
    detect_wildcard_imports,
    detect_unreachable_code,
    detect_duplicate_dict_keys
)

from app.analyzers.file_analyzer import (
    analyze_code,
    detect_structures,
    detect_long_lines,
    detect_long_functions,
    detect_syntax_errors,
    analyze_complexity,
    detect_duplicate_code
)

from app.analyzers.quality_scorer import calculate_quality_score
from app.report_generator import generate_json_report


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="CodeGuard AI - Python Static Code Analyzer"
    )

    parser.add_argument(
        "--path",
        type=str,
        default=".",
        help="Path to the Python project to analyze"
    )

    parser.add_argument(
        "--output",
        type=str,
        default="report.json",
        help="Path to the output JSON report"
    )

    args = parser.parse_args()

    if not Path(args.path).is_dir():
        parser.error(
            f"Invalid project directory: {Path(args.path)}"
        )

    return args


def should_skip_file(file):
    if any(
        directory in EXCLUDED_DIRECTORIES
        for directory in file.parts[:-1]
    ):
        return True

    return file.name in EXCLUDED_FILES


def detect_potential_bugs(file):
    detectors = {
        "bare_except": detect_bare_except,
        "mutable_defaults": detect_mutable_defaults,
        "none_comparison": detect_none_comparison,
        "unused_variables": detect_unused_variables,
        "print_statements": detect_print_statements,
        "empty_except": detect_empty_except,
        "mutable_class_attributes": detect_mutable_class_attributes,
        "wildcard_imports": detect_wildcard_imports,
        "unreachable_code": detect_unreachable_code,
        "duplicate_dict_keys": detect_duplicate_dict_keys
    }

    bugs = []

    for rule, detector in detectors.items():
        if DETECTION_RULES[rule]:
            bugs.extend(detector(file))

    bugs.sort(key=lambda bug: bug["line"])

    return bugs


def analyze_file(file):
    result = analyze_code(file)
    result["file"] = str(result["file"])

    long_lines = detect_long_lines(file)
    syntax_error = detect_syntax_errors(file)
    duplicates = detect_duplicate_code(file)

    file_report = {
        "file": str(file),
        "statistics": result,
        "syntax_error": syntax_error,
        "long_lines": long_lines,
        "duplicates": duplicates,
        "potential_bugs": [],
        "quality_score": None
    }

    if syntax_error is not None:
        return file_report

    structures = detect_structures(file)
    long_functions = detect_long_functions(file)
    complexity_results = analyze_complexity(file)

    bugs = detect_potential_bugs(file)

    quality = calculate_quality_score(
        bugs,
        long_lines,
        long_functions,
        complexity_results,
        duplicates
    )

    file_report["structures"] = structures
    file_report["long_functions"] = long_functions
    file_report["complexity"] = complexity_results
    file_report["potential_bugs"] = bugs
    file_report["quality_score"] = quality

    return file_report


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


def analyze_project(project_path):
    report_data = []

    for file in project_path.rglob("*.py"):
        if should_skip_file(file):
            continue

        file_report = analyze_file(file)

        print_file_report(file_report)

        report_data.append(file_report)

    total_lines = sum(
        report["statistics"]["total_lines"]
        for report in report_data
    )

    total_bugs = sum(
        len(report["potential_bugs"])
        for report in report_data
    )

    quality_scores = [
        report["quality_score"]["score"]
        for report in report_data
        if report["quality_score"] is not None
    ]

    average_quality_score = (
        round(sum(quality_scores) / len(quality_scores), 2)
        if quality_scores
        else None
    )

    return {
        "total_files": len(report_data),
        "total_lines": total_lines,
        "total_bugs": total_bugs,
        "average_quality_score": average_quality_score,
        "files": report_data
    }


def main():
    args = parse_arguments()

    project_path = Path(args.path)

    report = analyze_project(project_path)

    print_project_summary(report)

    generate_json_report(
        report,
        output_file=args.output
    )


if __name__ == "__main__":
    main()