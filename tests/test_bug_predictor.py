import pytest

from app.ml.bug_predictor import (
    PREDICTION_COLUMNS,
    prepare_prediction_features,
    predict_bugs,
    predict_project
)

from app.ml.model_trainer import (
    DecisionTreeClassifier,
    save_model
)


def create_sample_dataset():
    return [
        {
            "file": "low_risk.py",
            **{
                column: 10
                for column in PREDICTION_COLUMNS
            }
        },
        {
            "file": "high_risk.py",
            **{
                column: 100
                for column in PREDICTION_COLUMNS
            }
        }
    ]


def create_trained_model():
    model = DecisionTreeClassifier()

    model.fit(
        [[0] * 13, [100] * 13],
        [0, 1]
    )

    return model


def test_prepare_prediction_features():
    dataset = create_sample_dataset()

    features = prepare_prediction_features(dataset)

    assert len(features) == 2
    assert len(features[0]) == 13
    assert features[0] == [10.0] * 13
    assert features[1] == [100.0] * 13


def test_prepare_empty_prediction_features():
    assert prepare_prediction_features([]) == []


def test_invalid_prediction_features():
    dataset = create_sample_dataset()
    dataset[0]["total_lines"] = "invalid"

    with pytest.raises(
        ValueError,
        match="Invalid prediction features"
    ):
        prepare_prediction_features(dataset)


def test_missing_prediction_feature():
    dataset = create_sample_dataset()
    del dataset[0]["total_lines"]

    with pytest.raises(
        ValueError,
        match="Invalid prediction features"
    ):
        prepare_prediction_features(dataset)


def test_non_finite_prediction_features():
    dataset = create_sample_dataset()
    dataset[0]["total_lines"] = float("inf")

    with pytest.raises(
        ValueError,
        match="Invalid prediction features"
    ):
        prepare_prediction_features(dataset)


def test_predict_bugs():
    model = create_trained_model()
    dataset = create_sample_dataset()

    results = predict_bugs(model, dataset)

    assert len(results) == 2

    assert results[0] == {
        "file": "low_risk.py",
        "prediction": 0,
        "risk_level": "LOW"
    }

    assert results[1] == {
        "file": "high_risk.py",
        "prediction": 1,
        "risk_level": "HIGH"
    }


def test_predict_empty_dataset():
    model = create_trained_model()

    assert predict_bugs(model, []) == []


def test_predict_untrained_model():
    model = DecisionTreeClassifier()
    dataset = create_sample_dataset()

    with pytest.raises(
        ValueError,
        match="Model has not been trained"
    ):
        predict_bugs(model, dataset)


def test_prediction_count_mismatch():
    class InvalidModel:
        def predict(self, features):
            return [0]

    dataset = create_sample_dataset()

    with pytest.raises(
        ValueError,
        match="Prediction and dataset counts must match"
    ):
        predict_bugs(InvalidModel(), dataset)


def test_invalid_prediction_label():
    class InvalidModel:
        def predict(self, features):
            return [2, 2]

    dataset = create_sample_dataset()

    with pytest.raises(
        ValueError,
        match="Invalid prediction label"
    ):
        predict_bugs(InvalidModel(), dataset)


def test_predict_project(tmp_path):
    project = tmp_path / "sample_project"
    project.mkdir()

    source_file = project / "example.py"

    source_file.write_text(
        "def calculate(a, b):\n"
        "    return a + b\n",
        encoding="utf-8"
    )

    model = create_trained_model()
    model_path = tmp_path / "model.pkl"

    save_model(model, model_path)

    results = predict_project(project, model_path)

    assert len(results) == 1
    assert results[0]["file"].endswith("example.py")
    assert results[0]["prediction"] == 0
    assert results[0]["risk_level"] == "LOW"


def test_predict_project_missing_model(tmp_path):
    model_path = tmp_path / "missing_model.pkl"

    with pytest.raises(
        FileNotFoundError,
        match="Model not found"
    ):
        predict_project(tmp_path, model_path)