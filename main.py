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


def analyze_project(project_path):
    total_files = 0
    total_lines = 0
    total_bugs = 0
    total_quality_score = 0
    scored_files = 0
    report_data = []

    for file in project_path.rglob("*.py"):
        if any(
            directory in EXCLUDED_DIRECTORIES
            for directory in file.parts[:-1]
        ):
            continue

        if file.name in EXCLUDED_FILES:
            continue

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

        print("File:", result["file"])
        print("Total lines:", result["total_lines"])
        print("Empty lines:", result["empty_lines"])
        print("Comment lines:", result["comment_lines"])
        print("Code lines:", result["code_lines"])

        if syntax_error is not None:
            print("Syntax Error detected!")
            print("Line:", syntax_error["line"])
            print("Message:", syntax_error["message"])
            print("Code Quality Score: N/A (Syntax Error)")

        else:
            structures = detect_structures(file)
            long_functions = detect_long_functions(file)
            complexity_results = analyze_complexity(file)

            bugs = []

            if DETECTION_RULES["bare_except"]:
                bugs += detect_bare_except(file)

            if DETECTION_RULES["mutable_defaults"]:
                bugs += detect_mutable_defaults(file)

            if DETECTION_RULES["none_comparison"]:
                bugs += detect_none_comparison(file)

            if DETECTION_RULES["unused_variables"]:
                bugs += detect_unused_variables(file)

            if DETECTION_RULES["print_statements"]:
                bugs += detect_print_statements(file)

            if DETECTION_RULES["empty_except"]:
                bugs += detect_empty_except(file)

            if DETECTION_RULES["mutable_class_attributes"]:
                bugs += detect_mutable_class_attributes(file)

            if DETECTION_RULES["wildcard_imports"]:
                bugs += detect_wildcard_imports(file)

            if DETECTION_RULES["unreachable_code"]:
                bugs += detect_unreachable_code(file)

            if DETECTION_RULES["duplicate_dict_keys"]:
                bugs += detect_duplicate_dict_keys(file)

            bugs.sort(key=lambda bug: bug["line"])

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

            total_bugs += len(bugs)
            total_quality_score += quality["score"]
            scored_files += 1

            print("Functions:", len(structures["functions"]))
            print("Classes:", len(structures["classes"]))
            print("Function names:", structures["functions"])
            print("Class names:", structures["classes"])

            print("Long functions:", len(long_functions))

            for issue in long_functions:
                print(
                    f"  Warning: Function '{issue['name']}' "
                    f"has {issue['length']} lines "
                    f"(starts at line {issue['start_line']})"
                )

            print("Complexity Analysis:")

            for complexity_result in complexity_results:
                print(
                    f"  Function '{complexity_result['function']}': "
                    f"Complexity {complexity_result['complexity']}"
                )

                if complexity_result["complexity"] > 5:
                    print("    Warning: High function complexity!")

            print("Potential bugs:", len(bugs))

            for bug in bugs:
                print(
                    f"  [{bug['severity']}] "
                    f"Line {bug['line']}: "
                    f"{bug['message']}"
                )

            print(
                f"Code Quality Score: "
                f"{quality['score']}/100 "
                f"({quality['rating']})"
            )

        print("Long lines:", len(long_lines))

        for issue in long_lines:
            print(
                f"  Warning: Line {issue['line']} "
                f"has {issue['length']} characters"
            )

        print("Duplicate code blocks:", len(duplicates))

        for duplicate in duplicates:
            print(
                f"  Warning: Lines "
                f"{duplicate['first_occurrence']} and "
                f"{duplicate['duplicate_occurrence']} "
                f"contain {duplicate['lines']} repeated lines"
            )

        print("---------------------------")

        total_files += 1
        total_lines += result["total_lines"]

        report_data.append(file_report)

    average_quality_score = (
        round(total_quality_score / scored_files, 2)
        if scored_files > 0
        else None
    )

    print("Total Python files:", total_files)
    print("Total project lines:", total_lines)
    print("Total potential bugs:", total_bugs)

    if average_quality_score is not None:
        print(
            f"Average Code Quality Score: "
            f"{average_quality_score}/100"
        )
    else:
        print("Average Code Quality Score: N/A")

    return {
        "total_files": total_files,
        "total_lines": total_lines,
        "total_bugs": total_bugs,
        "average_quality_score": average_quality_score,
        "files": report_data
    }


def main():
    args = parse_arguments()

    project_path = Path(args.path)

    report = analyze_project(project_path)

    generate_json_report(
        report,
        output_file=args.output
    )


if __name__ == "__main__":
    main()