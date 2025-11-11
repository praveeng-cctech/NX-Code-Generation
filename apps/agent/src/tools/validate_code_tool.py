"""LangChain tool for validating C# code syntax."""

from langchain_core.tools import tool
from .validate_syntax import validate_csharp_syntax, check_nx_open_best_practices


@tool
def validate_code(code: str) -> str:
    """
    Validate C# NX Open code for syntax errors and best practices.

    Use this tool to check if generated C# code has syntax errors or violates
    NX Open API best practices before finalizing it.

    Args:
        code: The C# code to validate

    Returns:
        str: Validation results with errors and warnings
    """
    # Log tool invocation
    print(f"[TOOL] validate_code called (code length: {len(code)} chars)")
    
    is_valid, errors = validate_csharp_syntax(code)
    warnings = check_nx_open_best_practices(code)

    result = []

    if is_valid:
        result.append("✓ Syntax validation passed")
    else:
        result.append("✗ Syntax validation failed:")
        for error in errors:
            result.append(f"  - {error}")

    if warnings:
        result.append("\nWarnings:")
        for warning in warnings:
            result.append(f"  - {warning}")

    if is_valid and not warnings:
        result.append("\nCode looks good!")

    return "\n".join(result)
