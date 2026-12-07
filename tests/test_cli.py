import json
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MAIN_FILE = PROJECT_ROOT / "main.py"


def run_cli(*args):
    return subprocess.run(
        [sys.executable, str(MAIN_FILE), *args],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        timeout=30
    )


def test_cli_help():
    result = run_cli("--help")

    assert result.returncode == 0
    assert "--path" in result.stdout
    assert "--output" in result.stdout


def test_cli_default_execution(tmp_path):
    output_file = tmp_path / "report.json"

    result = run_cli(
        "--output", str(output_file)
    )

    assert result.returncode == 0
    assert "Total Python files:" in result.stdout
    assert output_file.exists()


def test_cli_custom_path(tmp_path):
    project = tmp_path / "sample_project"
    project.mkdir()

    source_file = project / "example.py"
    source_file.write_text("x = 10\n", encoding="utf-8")

    output_file = tmp_path / "report.json"

    result = run_cli(
        "--path", str(project),
        "--output", str(output_file)
    )

    assert result.returncode == 0
    assert "Total Python files: 1" in result.stdout


def test_cli_custom_output(tmp_path):
    output_file = tmp_path / "custom_report.json"

    result = run_cli(
        "--path", "app",
        "--output", str(output_file)
    )

    assert result.returncode == 0
    assert output_file.exists()


def test_cli_invalid_path(tmp_path):
    invalid_path = tmp_path / "nonexistent"

    result = run_cli(
        "--path", str(invalid_path)
    )

    assert result.returncode != 0
    assert "Invalid project directory" in result.stderr


def test_cli_json_report_content(tmp_path):
    output_file = tmp_path / "report.json"

    result = run_cli(
        "--path", "app",
        "--output", str(output_file)
    )

    assert result.returncode == 0

    with open(output_file, "r", encoding="utf-8") as f:
        report = json.load(f)

    assert "total_files" in report
    assert "total_lines" in report
    assert "total_bugs" in report
    assert "average_quality_score" in report
    assert "files" in report

    assert report["total_files"] > 0
    assert report["total_files"] == len(report["files"])