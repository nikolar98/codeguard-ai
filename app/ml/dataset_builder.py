import csv

from pathlib import Path

from app.project_analyzer import analyze_project
from app.ml.feature_extractor import extract_project_features


FEATURE_COLUMNS = [
    "file",
    "total_lines",
    "code_lines",
    "empty_lines",
    "comment_lines",
    "comment_ratio",
    "function_count",
    "class_count",
    "long_line_count",
    "long_function_count",
    "duplicate_block_count",
    "average_complexity",
    "maximum_complexity",
    "total_complexity"
]


def build_dataset(project_path):
    project_path = Path(project_path)

    if not project_path.is_dir():
        raise ValueError(
            f"Invalid project directory: {project_path}"
        )

    report = analyze_project(project_path)

    return extract_project_features(report)


def export_dataset(dataset, output_file="dataset.csv"):
    with open(
        output_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=FEATURE_COLUMNS
        )

        writer.writeheader()
        writer.writerows(dataset)

    return Path(output_file)


def generate_dataset(project_path, output_file="dataset.csv"):
    dataset = build_dataset(project_path)

    export_dataset(dataset, output_file)

    return dataset