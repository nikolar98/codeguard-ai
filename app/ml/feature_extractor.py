def extract_complexity_features(complexity_results):
    values = [
        result["complexity"]
        for result in complexity_results
    ]

    return {
        "average_complexity": (
            round(sum(values) / len(values), 2)
            if values else 0.0
        ),
        "maximum_complexity": max(values, default=0),
        "total_complexity": sum(values)
    }


def extract_file_features(file_report):
    if file_report["syntax_error"] is not None:
        return None

    statistics = file_report["statistics"]
    structures = file_report["structures"]

    total_lines = statistics["total_lines"]
    comment_lines = statistics["comment_lines"]

    features = {
        "total_lines": total_lines,
        "code_lines": statistics["code_lines"],
        "empty_lines": statistics["empty_lines"],
        "comment_lines": comment_lines,
        "comment_ratio": (
            round(comment_lines / total_lines, 4)
            if total_lines else 0.0
        ),
        "function_count": len(structures["functions"]),
        "class_count": len(structures["classes"]),
        "long_line_count": len(file_report["long_lines"]),
        "long_function_count": len(
            file_report["long_functions"]
        ),
        "duplicate_block_count": len(
            file_report["duplicates"]
        )
    }

    features.update(
        extract_complexity_features(
            file_report["complexity"]
        )
    )

    return features


def extract_project_features(project_report):
    dataset = []

    for file_report in project_report["files"]:
        features = extract_file_features(file_report)

        if features is not None:
            dataset.append({
                "file": file_report["file"],
                **features
            })

    return dataset