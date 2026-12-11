import argparse

from pathlib import Path

from app.project_analyzer import analyze_project

from app.console_reporter import (
    print_file_report,
    print_project_summary
)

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


def main():
    args = parse_arguments()

    project_path = Path(args.path)

    report = analyze_project(project_path)

    for file_report in report["files"]:
        print_file_report(file_report)

    print_project_summary(report)

    generate_json_report(
        report,
        output_file=args.output
    )


if __name__ == "__main__":
    main()