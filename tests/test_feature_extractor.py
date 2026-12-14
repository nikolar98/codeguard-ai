from app.ml.feature_extractor import (
    extract_complexity_features,
    extract_file_features,
    extract_project_features
)


def create_sample_report():
    return {
        "file": "example.py",
        "syntax_error": None,
        "statistics": {
            "total_lines": 100,
            "code_lines": 70,
            "empty_lines": 20,
            "comment_lines": 10
        },
        "structures": {
            "functions": ["calculate", "process"],
            "classes": ["Example"]
        },
        "long_lines": [{}],
        "long_functions": [{}],
        "duplicates": [{}],
        "complexity": [
            {"function": "calculate", "complexity": 3},
            {"function": "process", "complexity": 5}
        ]
    }


def test_extract_complexity_features():
    results = [
        {"function": "first", "complexity": 2},
        {"function": "second", "complexity": 4},
        {"function": "third", "complexity": 6}
    ]

    features = extract_complexity_features(results)

    assert features["average_complexity"] == 4.0
    assert features["maximum_complexity"] == 6
    assert features["total_complexity"] == 12


def test_empty_complexity_features():
    features = extract_complexity_features([])

    assert features["average_complexity"] == 0.0
    assert features["maximum_complexity"] == 0
    assert features["total_complexity"] == 0


def test_extract_file_features():
    report = create_sample_report()

    features = extract_file_features(report)

    assert features["total_lines"] == 100
    assert features["code_lines"] == 70
    assert features["empty_lines"] == 20
    assert features["comment_lines"] == 10
    assert features["comment_ratio"] == 0.1
    assert features["function_count"] == 2
    assert features["class_count"] == 1
    assert features["long_line_count"] == 1
    assert features["long_function_count"] == 1
    assert features["duplicate_block_count"] == 1
    assert features["average_complexity"] == 4.0
    assert features["maximum_complexity"] == 5
    assert features["total_complexity"] == 8


def test_feature_count():
    report = create_sample_report()

    features = extract_file_features(report)

    assert len(features) == 13

    assert all(
        isinstance(value, (int, float))
        for value in features.values()
    )


def test_file_with_syntax_error():
    report = {
        "file": "invalid.py",
        "syntax_error": {
            "line": 1,
            "message": "Invalid syntax"
        }
    }

    features = extract_file_features(report)

    assert features is None


def test_empty_file_features():
    report = create_sample_report()

    report["statistics"] = {
        "total_lines": 0,
        "code_lines": 0,
        "empty_lines": 0,
        "comment_lines": 0
    }

    report["structures"] = {
        "functions": [],
        "classes": []
    }

    report["complexity"] = []
    report["long_lines"] = []
    report["long_functions"] = []
    report["duplicates"] = []

    features = extract_file_features(report)

    assert len(features) == 13
    assert all(value == 0 for value in features.values())


def test_extract_project_features():
    report = {
        "files": [
            create_sample_report(),
            {
                "file": "invalid.py",
                "syntax_error": {
                    "line": 1,
                    "message": "Invalid syntax"
                }
            }
        ]
    }

    dataset = extract_project_features(report)

    assert len(dataset) == 1
    assert dataset[0]["file"] == "example.py"
    assert dataset[0]["total_lines"] == 100
    assert len(dataset[0]) == 14


def test_empty_project_features():
    report = {"files": []}

    dataset = extract_project_features(report)

    assert dataset == []