import csv

import pytest

from app.ml.dataset_builder import (
    FEATURE_COLUMNS,
    build_dataset,
    export_dataset,
    generate_dataset
)


def create_sample_project(tmp_path):
    project = tmp_path / "sample_project"
    project.mkdir()

    source_file = project / "example.py"

    source_file.write_text(
        "def calculate(a, b):\n"
        "    return a + b\n",
        encoding="utf-8"
    )

    return project


def test_build_dataset(tmp_path):
    project = create_sample_project(tmp_path)

    dataset = build_dataset(project)

    assert len(dataset) == 1
    assert dataset[0]["total_lines"] == 2
    assert dataset[0]["function_count"] == 1
    assert dataset[0]["class_count"] == 0
    assert dataset[0]["average_complexity"] == 1.0


def test_build_dataset_invalid_path(tmp_path):
    invalid_path = tmp_path / "nonexistent"

    with pytest.raises(
        ValueError,
        match="Invalid project directory"
    ):
        build_dataset(invalid_path)


def test_build_empty_dataset(tmp_path):
    dataset = build_dataset(tmp_path)

    assert dataset == []


def test_dataset_columns(tmp_path):
    project = create_sample_project(tmp_path)

    dataset = build_dataset(project)

    assert len(FEATURE_COLUMNS) == 14
    assert set(dataset[0].keys()) == set(FEATURE_COLUMNS)


def test_dataset_skips_syntax_errors(tmp_path):
    project = create_sample_project(tmp_path)

    invalid_file = project / "invalid.py"

    invalid_file.write_text(
        "def calculate(a, b)\n",
        encoding="utf-8"
    )

    dataset = build_dataset(project)

    assert len(dataset) == 1
    assert dataset[0]["file"].endswith("example.py")


def test_export_dataset(tmp_path):
    project = create_sample_project(tmp_path)

    dataset = build_dataset(project)

    output_file = tmp_path / "dataset.csv"

    result = export_dataset(dataset, output_file)

    assert result == output_file
    assert output_file.exists()

    with open(
        output_file,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)
        rows = list(reader)

        assert reader.fieldnames == FEATURE_COLUMNS
        assert len(rows) == 1
        assert rows[0]["total_lines"] == "2"
        assert rows[0]["function_count"] == "1"


def test_export_empty_dataset(tmp_path):
    output_file = tmp_path / "empty_dataset.csv"

    export_dataset([], output_file)

    assert output_file.exists()

    with open(
        output_file,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        assert reader.fieldnames == FEATURE_COLUMNS
        assert list(reader) == []


def test_generate_dataset(tmp_path):
    project = create_sample_project(tmp_path)

    output_file = tmp_path / "dataset.csv"

    dataset = generate_dataset(project, output_file)

    assert len(dataset) == 1
    assert output_file.exists()

    with open(
        output_file,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)
        rows = list(reader)

        assert len(rows) == len(dataset)
        assert reader.fieldnames == FEATURE_COLUMNS
        assert rows[0]["file"] == dataset[0]["file"]