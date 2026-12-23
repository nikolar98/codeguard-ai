
import pytest

from app.ml.model_evaluator import (
    calculate_metrics,
    evaluate_model,
)


class DummyModel:
    def predict(self, features):
        return [0, 0, 1, 1]


def test_calculate_metrics_perfect_predictions():
    result = calculate_metrics(
        [0, 0, 1, 1],
        [0, 0, 1, 1],
    )

    assert result["accuracy"] == 1.0
    assert result["precision"] == 1.0
    assert result["recall"] == 1.0
    assert result["f1_score"] == 1.0


def test_calculate_metrics_incorrect_predictions():
    result = calculate_metrics(
        [0, 0, 1, 1],
        [0, 1, 0, 1],
    )

    assert result["accuracy"] == 0.5
    assert result["precision"] == 0.5
    assert result["recall"] == 0.5
    assert result["f1_score"] == 0.5


def test_confusion_matrix():
    result = calculate_metrics(
        [0, 0, 1, 1],
        [0, 1, 0, 1],
    )

    matrix = result["confusion_matrix"]

    assert matrix["true_positive"] == 1
    assert matrix["true_negative"] == 1
    assert matrix["false_positive"] == 1
    assert matrix["false_negative"] == 1


def test_empty_evaluation_data():
    with pytest.raises(ValueError):
        calculate_metrics([], [])


def test_mismatched_predictions():
    with pytest.raises(ValueError):
        calculate_metrics([0, 1], [0])


def test_evaluate_model():
    model = DummyModel()

    result = evaluate_model(
        model,
        [[1], [2], [8], [9]],
        [0, 0, 1, 1],
    )

    assert result["accuracy"] == 1.0


def test_evaluate_model_invalid_features():
    model = DummyModel()

    with pytest.raises(ValueError):
        evaluate_model(model, [], [])
