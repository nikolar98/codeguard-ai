import csv

import pytest

from app.ml.model_trainer import (
    train_model,
    save_model,
    load_model,
    DecisionTreeClassifier,
)


def create_labeled_dataset(tmp_path):
    dataset_path = tmp_path / "labeled_dataset.csv"

    rows = [
        {"file": "a.py", "total_lines": 10, "function_count": 1, "target": 0},
        {"file": "b.py", "total_lines": 20, "function_count": 2, "target": 0},
        {"file": "c.py", "total_lines": 30, "function_count": 3, "target": 0},
        {"file": "d.py", "total_lines": 40, "function_count": 4, "target": 0},
        {"file": "e.py", "total_lines": 50, "function_count": 5, "target": 0},
        {"file": "f.py", "total_lines": 60, "function_count": 6, "target": 1},
        {"file": "g.py", "total_lines": 70, "function_count": 7, "target": 1},
        {"file": "h.py", "total_lines": 80, "function_count": 8, "target": 1},
        {"file": "i.py", "total_lines": 90, "function_count": 9, "target": 1},
        {"file": "j.py", "total_lines": 100, "function_count": 10, "target": 1},
    ]

    with dataset_path.open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.DictWriter(
            file, fieldnames=rows[0].keys()
        )
        writer.writeheader()
        writer.writerows(rows)

    return dataset_path


def test_train_model(tmp_path):
    dataset_path = create_labeled_dataset(tmp_path)

    model, accuracy = train_model(dataset_path)

    assert isinstance(model, DecisionTreeClassifier)
    assert 0 <= accuracy <= 1


def test_train_model_invalid_path(tmp_path):
    with pytest.raises(FileNotFoundError):
        train_model(tmp_path / "missing.csv")


def test_train_model_empty_dataset(tmp_path):
    dataset_path = tmp_path / "empty.csv"
    dataset_path.write_text(
        "file,total_lines,target\n",
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="empty"):
        train_model(dataset_path)


def test_train_model_missing_target_column(tmp_path):
    dataset_path = tmp_path / "invalid.csv"
    dataset_path.write_text(
        "file,total_lines\n"
        "a.py,10\n",
        encoding="utf-8"
    )

    with pytest.raises(ValueError):
        train_model(dataset_path)


def test_train_model_invalid_test_size(tmp_path):
    dataset_path = create_labeled_dataset(tmp_path)

    with pytest.raises(ValueError):
        train_model(dataset_path, test_size=1.5)


def test_save_and_load_model(tmp_path):
    dataset_path = create_labeled_dataset(tmp_path)

    model, _ = train_model(dataset_path)

    model_path = tmp_path / "model.pkl"

    save_model(model, model_path)
    loaded_model = load_model(model_path)

    assert isinstance(loaded_model, DecisionTreeClassifier)


def test_decision_tree_predictions():
    model = DecisionTreeClassifier()

    features = [[1], [2], [8], [9]]
    labels = [0, 0, 1, 1]

    model.fit(features, labels)

    predictions = model.predict([[1], [9]])

    assert predictions == [0, 1]