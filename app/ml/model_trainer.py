import csv
import math
import pickle
import random
from pathlib import Path


class DecisionTreeClassifier:
    def __init__(self, max_depth=5, min_samples_split=2):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.tree = None

    def _gini(self, labels):
        if not labels:
            return 0

        probabilities = [
            labels.count(label) / len(labels)
            for label in set(labels)
        ]

        return 1 - sum(p ** 2 for p in probabilities)

    def _best_split(self, features, labels):
        best_gain = 0
        best_split = None
        parent_gini = self._gini(labels)

        for feature_index in range(len(features[0])):
            values = sorted(set(
                row[feature_index] for row in features
            ))

            thresholds = [
                (values[i] + values[i + 1]) / 2
                for i in range(len(values) - 1)
            ]

            for threshold in thresholds:
                left = [
                    i for i, row in enumerate(features)
                    if row[feature_index] <= threshold
                ]

                right = [
                    i for i, row in enumerate(features)
                    if row[feature_index] > threshold
                ]

                if not left or not right:
                    continue

                left_labels = [labels[i] for i in left]
                right_labels = [labels[i] for i in right]

                weighted_gini = (
                    len(left) / len(labels) * self._gini(left_labels)
                    + len(right) / len(labels) * self._gini(right_labels)
                )

                gain = parent_gini - weighted_gini

                if gain > best_gain:
                    best_gain = gain
                    best_split = (feature_index, threshold)

        return best_split

    def _build_tree(self, features, labels, depth):
        majority_class = max(
            set(labels),
            key=labels.count
        )

        if (
            len(set(labels)) == 1
            or depth >= self.max_depth
            or len(labels) < self.min_samples_split
        ):
            return {"prediction": majority_class}

        split = self._best_split(features, labels)

        if split is None:
            return {"prediction": majority_class}

        feature_index, threshold = split

        left_features = []
        left_labels = []
        right_features = []
        right_labels = []

        for row, label in zip(features, labels):
            if row[feature_index] <= threshold:
                left_features.append(row)
                left_labels.append(label)
            else:
                right_features.append(row)
                right_labels.append(label)

        return {
            "feature": feature_index,
            "threshold": threshold,
            "left": self._build_tree(
                left_features, left_labels, depth + 1
            ),
            "right": self._build_tree(
                right_features, right_labels, depth + 1
            ),
        }

    def fit(self, features, labels):
        if not features or len(features) != len(labels):
            raise ValueError("Invalid training data.")

        self.tree = self._build_tree(features, labels, 0)
        return self

    def _predict_one(self, row, node):
        if "prediction" in node:
            return node["prediction"]

        if row[node["feature"]] <= node["threshold"]:
            return self._predict_one(row, node["left"])

        return self._predict_one(row, node["right"])

    def predict(self, features):
        if self.tree is None:
            raise ValueError("Model has not been trained.")

        return [
            self._predict_one(row, self.tree)
            for row in features
        ]


def train_model(
    dataset_path,
    target_column="target",
    test_size=0.2,
    random_state=42,
):
    dataset_path = Path(dataset_path)

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {dataset_path}"
        )

    if not 0 < test_size < 1:
        raise ValueError("test_size must be between 0 and 1.")

    with dataset_path.open(
        "r", encoding="utf-8", newline=""
    ) as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames or target_column not in reader.fieldnames:
            raise ValueError(
                f"Dataset must contain a '{target_column}' column."
            )

        rows = list(reader)
        columns = reader.fieldnames

    if not rows:
        raise ValueError("Dataset is empty.")

    feature_columns = [
        column for column in columns
        if column not in ("file", target_column)
    ]

    if not feature_columns:
        raise ValueError("Dataset contains no feature columns.")

    features = []
    labels = []

    for row in rows:
        try:
            values = [
                float(row[column]) for column in feature_columns
            ]
            label = int(row[target_column])

            if not all(math.isfinite(value) for value in values):
                raise ValueError

        except (ValueError, TypeError):
            raise ValueError("Dataset contains invalid values.")

        features.append(values)
        labels.append(label)

    if len(set(labels)) < 2:
        raise ValueError("Dataset must contain at least two classes.")

    indices = list(range(len(features)))
    random.Random(random_state).shuffle(indices)

    test_count = max(1, math.ceil(len(indices) * test_size))

    if test_count >= len(indices):
        raise ValueError("Not enough samples for training.")

    test_indices = indices[:test_count]
    train_indices = indices[test_count:]

    X_train = [features[i] for i in train_indices]
    y_train = [labels[i] for i in train_indices]

    X_test = [features[i] for i in test_indices]
    y_test = [labels[i] for i in test_indices]

    model = DecisionTreeClassifier(max_depth=5)
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = sum(
        actual == predicted
        for actual, predicted in zip(y_test, predictions)
    ) / len(y_test)

    return model, accuracy


def save_model(model, model_path):
    model_path = Path(model_path)
    model_path.parent.mkdir(parents=True, exist_ok=True)

    with model_path.open("wb") as file:
        pickle.dump(model, file)


def load_model(model_path):
    model_path = Path(model_path)

    if not model_path.exists():
        raise FileNotFoundError(
            f"Model not found: {model_path}"
        )

    with model_path.open("rb") as file:
        return pickle.load(file)