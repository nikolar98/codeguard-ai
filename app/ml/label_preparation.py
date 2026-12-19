
import csv

from pathlib import Path


def validate_labels(labels):
    if not isinstance(labels, dict):
        raise ValueError("Labels must be a dictionary")

    for filename, label in labels.items():
        if not isinstance(filename, str) or not filename.strip():
            raise ValueError("Filename cannot be empty")

        if type(label) is not int or label not in (0, 1):
            raise ValueError("Labels must be either 0 or 1")

    return True


def prepare_labeled_dataset(dataset, labels):
    validate_labels(labels)

    labeled_dataset = []

    for row in dataset:
        filename = row["file"]

        if filename not in labels:
            raise ValueError(
                f"Missing label for file: {filename}"
            )

        labeled_row = row.copy()
        labeled_row["target"] = labels[filename]

        labeled_dataset.append(labeled_row)

    return labeled_dataset


def export_labeled_dataset(dataset, output_path):
    output_path = Path(output_path)

    fieldnames = (
        list(dataset[0].keys())
        if dataset
        else ["file", "target"]
    )

    if "target" not in fieldnames:
        fieldnames.append("target")

    with open(
        output_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(dataset)

    return output_path
