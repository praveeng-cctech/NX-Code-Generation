"""LangChain tool for searching NX Open documentation."""

from langchain_core.tools import tool
from typing import Annotated


@tool
def search_nx_docs(query: Annotated[str, "What to search for in NX Open documentation"]) -> str:
    """
    Search NX Open API documentation for classes, methods, and examples.

    Use this tool when you need to:
    - Find the correct NX Open API for a specific task
    - Look up method signatures or parameters
    - Find examples of how to use an API
    - Understand NX Open concepts

    Args:
        query: Search query (e.g., "how to iterate faces", "Body.GetFaces", "fillet validation")

    Returns:
        str: Relevant documentation snippets and API references
    """
    # Import the NX Open reference
    from agent.utils.nx_open_reference import COMMON_PATTERNS, NX_OPEN_NAMESPACES

    query_lower = query.lower()
    results = []

    # Search common patterns
    for pattern_name, pattern_code in COMMON_PATTERNS.items():
        if any(term in pattern_name.lower() or term in pattern_code.lower()
               for term in query_lower.split()):
            results.append(f"Pattern: {pattern_name}\n```csharp\n{pattern_code}\n```")

    if not results:
        results.append(f"No exact matches found for '{query}'.")
        results.append("\nAvailable patterns:")
        for pattern_name in COMMON_PATTERNS.keys():
            results.append(f"  - {pattern_name}")
        results.append("\nCommon namespaces:")
        results.append(NX_OPEN_NAMESPACES)

    return "\n\n".join(results)
