"""Tool for validating C# code syntax."""

import re
from typing import Optional


def validate_csharp_syntax(code: str) -> tuple[bool, list[str]]:
    """
    Perform basic syntax validation on C# code.

    This is a lightweight validation that checks for common syntax issues.
    For full compilation checking, you would need to use the C# compiler (Roslyn).

    Args:
        code: The C# code to validate

    Returns:
        tuple: (is_valid, list of error messages)
    """
    errors = []

    if not code or not code.strip():
        return False, ["Code is empty"]

    # Check for balanced braces
    open_braces = code.count("{")
    close_braces = code.count("}")
    if open_braces != close_braces:
        errors.append(
            f"Unbalanced braces: {open_braces} opening, {close_braces} closing"
        )

    # Check for balanced parentheses
    open_parens = code.count("(")
    close_parens = code.count(")")
    if open_parens != close_parens:
        errors.append(
            f"Unbalanced parentheses: {open_parens} opening, {close_parens} closing"
        )

    # Check for balanced brackets
    open_brackets = code.count("[")
    close_brackets = code.count("]")
    if open_brackets != close_brackets:
        errors.append(
            f"Unbalanced brackets: {open_brackets} opening, {close_brackets} closing"
        )

    # Check for at least one namespace
    if not re.search(r"namespace\s+[\w.]+", code):
        errors.append("No namespace declaration found")

    # Check for at least one class
    if not re.search(r"class\s+\w+", code):
        errors.append("No class declaration found")

    # Check for using statements (NX Open should have some)
    if "using" not in code:
        errors.append("No 'using' statements found")

    # Check for common NX Open namespaces
    nx_namespaces = ["NXOpen", "NXOpen.UF"]
    has_nx_namespace = any(ns in code for ns in nx_namespaces)
    if not has_nx_namespace:
        errors.append(
            f"No NX Open namespaces found (expected one of: {', '.join(nx_namespaces)})"
        )

    # Check for incomplete statements (lines ending with operators)
    incomplete_pattern = r"[+\-*/=<>]\s*$"
    lines = code.split("\n")
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped and not stripped.startswith("//") and re.search(incomplete_pattern, stripped):
            errors.append(f"Line {i} may have incomplete statement: {stripped[:50]}")

    is_valid = len(errors) == 0
    return is_valid, errors


def check_nx_open_best_practices(code: str) -> list[str]:
    """
    Check for NX Open API best practices.

    Args:
        code: The C# code to check

    Returns:
        list: List of warnings/suggestions
    """
    warnings = []

    # Check for session management
    if "Session.GetSession()" not in code and "Session" in code:
        warnings.append("Consider using Session.GetSession() for proper session management")

    # Check for part management
    if "Part" in code and "WorkPart" not in code:
        warnings.append("Consider accessing the WorkPart for model operations")

    # Check for error handling
    if "try" not in code or "catch" not in code:
        warnings.append("Consider adding try-catch blocks for error handling")

    # Check for disposal/cleanup
    if "new" in code and "Dispose" not in code and "using" not in code.lower():
        warnings.append(
            "Consider using 'using' statements or calling Dispose() for resource cleanup"
        )

    return warnings
