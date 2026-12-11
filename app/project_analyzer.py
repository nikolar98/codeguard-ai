from app.config import (
    DETECTION_RULES,
    EXCLUDED_DIRECTORIES,
    EXCLUDED_FILES
)

from app.analyzers.bug_detector import (
    detect_bare_except,
    detect_mutable_defaults,
    detect_none_comparison,
    detect_unused_variables,
    detect_print_statements,
    detect_empty_except,
    detect_mutable_class_attributes,
    detect_wildcard_imports,
    detect_unreachable_code,
    detect_duplicate_dict_keys
)

from app.analyzers.file_analyzer import (
    analyze_code,
    detect_structures,
    detect_long_lines,
    detect_long_functions,
    detect_syntax_errors,
    analyze_complexity,
    detect_duplicate_code
)

from app.analyzers.quality_scorer import calculate_quality_score


def should_skip_file(file, project_path):
    relative_path = file.relative_to(project_path)

    if any(
        directory in EXCLUDED_DIRECTORIES
        for directory in relative_path.parts[:-1]
    ):
        return True

    return file.name in EXCLUDED_FILES


def detect_potential_bugs(file):
    detectors = {
        "bare_except": detect_bare_except,
        "mutable_defaults": detect_mutable_defaults,
        "none_comparison": detect_none_comparison,
        "unused_variables": detect_unused_variables,
        "print_statements": detect_print_statements,
        "empty_except": detect_empty_except,
        "mutable_class_attributes": detect_mutable_class_attributes,
        "wildcard_imports": detect_wildcard_imports,
        "unreachable_code": detect_unreachable_code,
        "duplicate_dict_keys": detect_duplicate_dict_keys
    }

    bugs = []

    for rule, detector in detectors.items():
        if DETECTION_RULES[rule]:
            bugs.extend(detector(file))

    bugs.sort(key=lambda bug: bug["line"])

    return bugs


def analyze_file(file):
    result = analyze_code(file)
    result["file"] = str(result["file"])

    long_lines = detect_long_lines(file)
    syntax_error = detect_syntax_errors(file)
    duplicates = detect_duplicate_code(file)

    file_report = {
        "file": str(file),
        "statistics": result,
        "syntax_error": syntax_error,
        "long_lines": long_lines,
        "duplicates": duplicates,
        "potential_bugs": [],
        "quality_score": None
    }

    if syntax_error is not None:
        return file_report

    structures = detect_structures(file)
    long_functions = detect_long_functions(file)
    complexity_results = analyze_complexity(file)

    bugs = detect_potential_bugs(file)

    quality = calculate_quality_score(
        bugs,
        long_lines,
        long_functions,
        complexity_results,
        duplicates
    )

    file_report["structures"] = structures
    file_report["long_functions"] = long_functions
    file_report["complexity"] = complexity_results
    file_report["potential_bugs"] = bugs
    file_report["quality_score"] = quality

    return file_report


def calculate_project_statistics(report_data):
    total_lines = sum(
        report["statistics"]["total_lines"]
        for report in report_data
    )

    total_bugs = sum(
        len(report["potential_bugs"])
        for report in report_data
    )

    quality_scores = [
        report["quality_score"]["score"]
        for report in report_data
        if report["quality_score"] is not None
    ]

    average_quality_score = (
        round(sum(quality_scores) / len(quality_scores), 2)
        if quality_scores
        else None
    )

    return {
        "total_files": len(report_data),
        "total_lines": total_lines,
        "total_bugs": total_bugs,
        "average_quality_score": average_quality_score,
        "files": report_data
    }


def analyze_project(project_path):
    report_data = []

    for file in project_path.rglob("*.py"):
        if should_skip_file(file, project_path):
            continue

        file_report = analyze_file(file)

        report_data.append(file_report)

    return calculate_project_statistics(report_data)