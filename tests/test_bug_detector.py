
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


def test_detect_bare_except(tmp_path):
    test_file = tmp_path / "example.py"

    test_file.write_text(
        "try:\n"
        "    x = 10 / 0\n"
        "except:\n"
        "    print('Error')\n",
        encoding="utf-8"
    )

    bugs = detect_bare_except(test_file)

    assert len(bugs) == 1
    assert bugs[0]["line"] == 3
    assert bugs[0]["type"] == "bare_except"
    assert bugs[0]["severity"] == "MEDIUM"


def test_no_bare_except(tmp_path):
    test_file = tmp_path / "example.py"

    test_file.write_text(
        "try:\n"
        "    x = 10 / 0\n"
        "except ZeroDivisionError:\n"
        "    print('Error')\n",
        encoding="utf-8"
    )

    bugs = detect_bare_except(test_file)

    assert bugs == []


def test_detect_mutable_defaults(tmp_path):
    test_file = tmp_path / "example.py"

    test_file.write_text(
        "def add_item(item, items=[]):\n"
        "    items.append(item)\n"
        "    return items\n",
        encoding="utf-8"
    )

    bugs = detect_mutable_defaults(test_file)

    assert len(bugs) == 1
    assert bugs[0]["line"] == 1
    assert bugs[0]["type"] == "mutable_default"
    assert bugs[0]["severity"] == "HIGH"


def test_no_mutable_defaults(tmp_path):
    test_file = tmp_path / "example.py"

    test_file.write_text(
        "def add_item(item, items=None):\n"
        "    if items is None:\n"
        "        items = []\n"
        "    items.append(item)\n"
        "    return items\n",
        encoding="utf-8"
    )

    bugs = detect_mutable_defaults(test_file)

    assert bugs == []


def test_detect_none_comparison(tmp_path):
    test_file = tmp_path / "example.py"

    test_file.write_text(
        "x = None\n"
        "if x == None:\n"
        "    print('Missing')\n",
        encoding="utf-8"
    )

    bugs = detect_none_comparison(test_file)

    assert len(bugs) == 1
    assert bugs[0]["line"] == 2
    assert bugs[0]["type"] == "none_comparison"
    assert bugs[0]["severity"] == "LOW"


def test_no_none_comparison(tmp_path):
    test_file = tmp_path / "example.py"

    test_file.write_text(
        "x = None\n"
        "if x is None:\n"
        "    print('Missing')\n",
        encoding="utf-8"
    )

    bugs = detect_none_comparison(test_file)

    assert bugs == []


def test_detect_unused_variable(tmp_path):
    source = """
def calculate():
    used = 10
    unused = 20
    return used
"""

    file = tmp_path / "example.py"
    file.write_text(source, encoding="utf-8")

    result = detect_unused_variables(file)

    assert len(result) == 1
    assert result[0]["type"] == "unused_variable"
    assert result[0]["severity"] == "LOW"
    assert "unused" in result[0]["message"]


def test_no_unused_variables(tmp_path):
    source = """
def calculate():
    price = 100
    tax = 20
    return price + tax
"""

    file = tmp_path / "example.py"
    file.write_text(source, encoding="utf-8")

    result = detect_unused_variables(file)

    assert result == []


def test_detect_print_statements(tmp_path):
    file = tmp_path / "example.py"

    file.write_text(
        "print('Debug message')\n",
        encoding="utf-8"
    )

    result = detect_print_statements(file)

    assert len(result) == 1
    assert result[0]["type"] == "print_statement"
    assert result[0]["severity"] == "LOW"
    assert result[0]["line"] == 1


def test_no_print_statements(tmp_path):
    file = tmp_path / "example.py"

    file.write_text(
        "import logging\n"
        "logging.info('Message')\n",
        encoding="utf-8"
    )

    result = detect_print_statements(file)

    assert result == []


def test_detect_empty_except(tmp_path):
    file = tmp_path / "example.py"

    file.write_text(
        "try:\n"
        "    result = 10 / 0\n"
        "except ZeroDivisionError:\n"
        "    pass\n",
        encoding="utf-8"
    )

    result = detect_empty_except(file)

    assert len(result) == 1
    assert result[0]["type"] == "empty_except"
    assert result[0]["severity"] == "MEDIUM"
    assert result[0]["line"] == 3


def test_no_empty_except(tmp_path):
    file = tmp_path / "example.py"

    file.write_text(
        "try:\n"
        "    result = 10 / 0\n"
        "except ZeroDivisionError:\n"
        "    raise\n",
        encoding="utf-8"
    )

    result = detect_empty_except(file)

    assert result == []


def test_detect_mutable_class_attribute(tmp_path):
    file = tmp_path / "example.py"

    file.write_text(
        "class User:\n"
        "    items = []\n",
        encoding="utf-8"
    )

    result = detect_mutable_class_attributes(file)

    assert len(result) == 1
    assert result[0]["type"] == "mutable_class_attribute"
    assert result[0]["severity"] == "MEDIUM"
    assert result[0]["line"] == 2


def test_no_mutable_class_attribute(tmp_path):
    file = tmp_path / "example.py"

    file.write_text(
        "class User:\n"
        "    def __init__(self):\n"
        "        self.items = []\n",
        encoding="utf-8"
    )

    result = detect_mutable_class_attributes(file)

    assert result == []


def test_detect_wildcard_import(tmp_path):
    file = tmp_path / "example.py"

    file.write_text(
        "from math import *\n",
        encoding="utf-8"
    )

    result = detect_wildcard_imports(file)

    assert len(result) == 1
    assert result[0]["type"] == "wildcard_import"
    assert result[0]["severity"] == "LOW"
    assert result[0]["line"] == 1


def test_no_wildcard_import(tmp_path):
    file = tmp_path / "example.py"

    file.write_text(
        "from math import sqrt\n",
        encoding="utf-8"
    )

    result = detect_wildcard_imports(file)

    assert result == []


def test_detect_unreachable_code(tmp_path):
    file = tmp_path / "example.py"

    file.write_text(
        "def example():\n"
        "    return 10\n"
        "    print('Hello')\n",
        encoding="utf-8"
    )

    result = detect_unreachable_code(file)

    assert len(result) == 1
    assert result[0]["type"] == "unreachable_code"
    assert result[0]["severity"] == "MEDIUM"
    assert result[0]["line"] == 3


def test_no_unreachable_code(tmp_path):
    file = tmp_path / "example.py"

    file.write_text(
        "def example():\n"
        "    print('Hello')\n"
        "    return 10\n",
        encoding="utf-8"
    )

    result = detect_unreachable_code(file)

    assert result == []

def test_detect_duplicate_dict_keys(tmp_path):
    file = tmp_path / "example.py"

    file.write_text(
        "data = {'name': 'Marko', 'name': 'Petar'}\n",
        encoding="utf-8"
    )

    result = detect_duplicate_dict_keys(file)

    assert len(result) == 1
    assert result[0]["type"] == "duplicate_dict_key"
    assert result[0]["severity"] == "MEDIUM"
    assert result[0]["line"] == 1


def test_no_duplicate_dict_keys(tmp_path):
    file = tmp_path / "example.py"

    file.write_text(
        "data = {'name': 'Marko', 'age': 25}\n",
        encoding="utf-8"
    )

    result = detect_duplicate_dict_keys(file)

    assert result == []