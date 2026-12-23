import math

from app.ml.dataset_builder import (
    FEATURE_COLUMNS,
    build_dataset
)

from app.ml.model_trainer import load_model


PREDICTION_COLUMNS = [
    column for column in FEATURE_COLUMNS
    if column != "file"
]


def prepare_prediction_features(dataset):
    features = []

    for row in dataset:
        try:
            values = [
                float(row[column])
                for column in PREDICTION_COLUMNS
            ]

            if not all(math.isfinite(value) for value in values):
                raise ValueError

        except (KeyError, ValueError, TypeError):
            raise ValueError(
                "Invalid prediction features."
            )

        features.append(values)

    return features


def predict_bugs(model, dataset):
    if not dataset:
        return []

    features = prepare_prediction_features(dataset)

    predictions = model.predict(features)

    if len(predictions) != len(dataset):
        raise ValueError(
            "Prediction and dataset counts must match."
        )

    results = []

    for row, prediction in zip(dataset, predictions):
        if prediction not in (0, 1):
            raise ValueError("Invalid prediction label.")

        results.append({
            "file": row["file"],
            "prediction": prediction,
            "risk_level": (
                "HIGH" if prediction == 1 else "LOW"
            )
        })

    return results


def predict_project(project_path, model_path):
    model = load_model(model_path)

    dataset = build_dataset(project_path)

    return predict_bugs(model, dataset)