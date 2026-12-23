
def calculate_metrics(y_true, y_pred, positive_label=1):
    if not y_true:
        raise ValueError("Evaluation data cannot be empty.")

    if len(y_true) != len(y_pred):
        raise ValueError("Prediction and label counts must match.")

    labels = set(y_true) | set(y_pred)

    if len(labels) != 2:
        raise ValueError("Exactly two classes are required.")

    if positive_label not in labels:
        raise ValueError("Positive label not found.")

    true_positive = sum(
        actual == positive_label and predicted == positive_label
        for actual, predicted in zip(y_true, y_pred)
    )

    true_negative = sum(
        actual != positive_label and predicted != positive_label
        for actual, predicted in zip(y_true, y_pred)
    )

    false_positive = sum(
        actual != positive_label and predicted == positive_label
        for actual, predicted in zip(y_true, y_pred)
    )

    false_negative = sum(
        actual == positive_label and predicted != positive_label
        for actual, predicted in zip(y_true, y_pred)
    )

    accuracy = (true_positive + true_negative) / len(y_true)

    precision_denominator = true_positive + false_positive
    precision = (
        true_positive / precision_denominator
        if precision_denominator else 0
    )

    recall_denominator = true_positive + false_negative
    recall = (
        true_positive / recall_denominator
        if recall_denominator else 0
    )

    f1_denominator = precision + recall
    f1_score = (
        2 * precision * recall / f1_denominator
        if f1_denominator else 0
    )

    return {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1_score,
        "confusion_matrix": {
            "true_positive": true_positive,
            "true_negative": true_negative,
            "false_positive": false_positive,
            "false_negative": false_negative,
        },
    }


def evaluate_model(model, features, labels):
    if not features:
        raise ValueError("Evaluation features cannot be empty.")

    if len(features) != len(labels):
        raise ValueError("Feature and label counts must match.")

    predictions = model.predict(features)

    return calculate_metrics(labels, predictions)
