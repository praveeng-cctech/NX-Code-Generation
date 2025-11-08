"""Tool for reading validation rules from text files."""

from pathlib import Path
from typing import Optional


def read_rules_from_file(file_path: str) -> str:
    """
    Read validation rules from a text file.

    Args:
        file_path: Path to the rules text file

    Returns:
        str: Content of the rules file

    Raises:
        FileNotFoundError: If the file doesn't exist
        IOError: If there's an error reading the file
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Rules file not found: {file_path}")

    if not path.is_file():
        raise ValueError(f"Path is not a file: {file_path}")

    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read().strip()

        if not content:
            raise ValueError(f"Rules file is empty: {file_path}")

        return content
    except UnicodeDecodeError:
        raise IOError(f"Could not decode file (not UTF-8): {file_path}")
    except Exception as e:
        raise IOError(f"Error reading rules file: {str(e)}")


def validate_rules_format(rules_text: str) -> tuple[bool, Optional[str]]:
    """
    Validate the format of rules text.

    Args:
        rules_text: The rules text to validate

    Returns:
        tuple: (is_valid, error_message)
    """
    if not rules_text or not rules_text.strip():
        return False, "Rules text is empty"

    lines = rules_text.strip().split("\n")
    non_empty_lines = [line for line in lines if line.strip() and not line.strip().startswith("#")]

    if not non_empty_lines:
        return False, "No valid rules found (only comments or empty lines)"

    # Basic validation: check for minimum length
    if len(rules_text) < 10:
        return False, "Rules text is too short (minimum 10 characters)"

    return True, None
