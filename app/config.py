DETECTION_RULES = {
    "bare_except": True,
    "mutable_defaults": True,
    "none_comparison": True,
    "unused_variables": True,
    "print_statements": False,
    "empty_except": True,
    "mutable_class_attributes": True,
    "wildcard_imports": True,
    "unreachable_code": True,
    "duplicate_dict_keys": True
}

EXCLUDED_DIRECTORIES = {
    ".venv",
    ".git",
    "__pycache__",
    ".idea",
    ".pytest_cache",
    "tests"
}

EXCLUDED_FILES = {
    "__init__.py"
}