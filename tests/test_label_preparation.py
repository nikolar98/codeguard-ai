
import csv

import pytest

from app.ml.label_preparation import (
    validate_labels,
    prepare_labeled_dataset,
    export_labeled_dataset
)


def test_validate_labels():
    labels = {
        "example.py": 1,
        "main.py": 0
    }

    assert validate_labels(labels) is True


def test_validate_labels_invalid_value():
    labels = {
        "example.py": 2
    }

    with pytest.raises(ValueError):
        validate_labels(labels)


def test_validate_labels_invalid_type():
    labels = {
        "example.py": "bug"
    }

    with pytest.raises(ValueError):
        validate_labels(labels)


def test_validate_labels_empty_filename():
    labels = {
        "": 1
    }

    with pytest.raises(ValueError):
        validate_labels(labels)


def test_prepare_labeled_dataset():
    dataset = [
        {"file": "example.py", "total_lines": 10},
        {"file": "main.py", "total_lines": 20}
    ]

    labels = {
        "example.py": 1,
        "main.py": 0
    }

    result = prepare_labeled_dataset(dataset, labels)

    assert len(result) == 2
    assert result[0]["target"] == 1
    assert result[1]["target"] == 0


def test_prepare_labeled_dataset_missing_label():
    dataset = [
        {"file": "example.py", "total_lines": 10}
    ]

    labels = {}

    with pytest.raises(ValueError):
        prepare_labeled_dataset(dataset, labels)


def test_export_labeled_dataset(tmp_path):
    dataset = [
        {"file": "example.py", "total_lines": 10, "target": 1}
    ]

    output_file = tmp_path / "labeled_dataset.csv"

    export_labeled_dataset(dataset, output_file)

    assert output_file.exists()

    with open(
        output_file,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)
        rows = list(reader)

        assert "target" in reader.fieldnames
        assert len(rows) == 1
        assert rows[0]["target"] == "1"


def test_export_empty_labeled_dataset(tmp_path):
    output_file = tmp_path / "empty_labeled_dataset.csv"

    export_labeled_dataset([], output_file)

    assert output_file.exists()

    with open(
        output_file,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        assert "target" in reader.fieldnames
        assert list(reader) == []
