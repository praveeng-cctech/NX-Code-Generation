"""LangChain tool for searching NX Open documentation using Perplexity API."""

from langchain_core.tools import tool
from typing import Annotated
import os
import requests


@tool
def search_nx_docs(query: str) -> str:
    """
    Search NX Open API documentation for relevant classes, methods, and examples using Perplexity AI.

    Args:
        query: What to search for in NX Open documentation

    Returns:
        Relevant NX Open API information from live documentation
    """
    # Log tool invocation
    print(f"[TOOL] search_nx_docs called with query: '{query}'")
    
    # Check for Perplexity API key
    perplexity_api_key = os.getenv("PERPLEXITY_API_KEY")
    
    if not perplexity_api_key or perplexity_api_key == "your_perplexity_api_key_here":
        print("[TOOL] WARNING: PERPLEXITY_API_KEY not set, falling back to static patterns")
        return _fallback_search(query)
    
    try:
        # Use Perplexity API for real-time search
        result = _search_with_perplexity(query, perplexity_api_key)
        print(f"[TOOL] Perplexity search successful (result length: {len(result)} chars)")
        return result
    except Exception as e:
        print(f"[TOOL] Perplexity search failed: {e}, falling back to static patterns")
        return _fallback_search(query)


def _search_with_perplexity(query: str, api_key: str) -> str:
    """Search using Perplexity API."""
    
    # Construct focused prompt for NX Open API
    search_prompt = f"""Search for Siemens NX Open API documentation about: {query}

Please provide:
1. The correct C# class and namespace to use
2. Specific properties or methods to access the data
3. A complete, working C# code example
4. Any important considerations or common mistakes

Focus on official Siemens NX Open API documentation and working code examples."""

    url = "https://api.perplexity.ai/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "sonar",  # Online search model
        "messages": [
            {
                "role": "system",
                "content": "You are an expert in Siemens NX Open API. Provide accurate, working C# code examples with proper namespaces and API usage. Always include complete, compilable code snippets."
            },
            {
                "role": "user",
                "content": search_prompt
            }
        ],
        "temperature": 0.2,
        "max_tokens": 2000
    }
    
    response = requests.post(url, json=payload, headers=headers, timeout=30)
    response.raise_for_status()
    
    result = response.json()
    content = result["choices"][0]["message"]["content"]
    
    # Add source attribution
    citations = result.get("citations", [])
    if citations:
        content += "\n\n**Sources:**\n"
        for i, citation in enumerate(citations[:3], 1):
            content += f"{i}. {citation}\n"
    
    return content


def _fallback_search(query: str) -> str:
    """Fallback to static patterns when Perplexity API is not available."""
    # Import here to avoid circular imports and use correct path
    from utils.nx_open_reference import COMMON_PATTERNS, NX_OPEN_NAMESPACES

    query_lower = query.lower()
    results = []

    # Search common patterns
    for pattern_name, pattern_code in COMMON_PATTERNS.items():
        if any(term in pattern_name.lower() or term in pattern_code.lower()
               for term in query_lower.split()):
            results.append(f"Pattern: {pattern_name}\n```csharp\n{pattern_code}\n```")

    if not results:
        results.append(f"⚠️ No exact matches found for '{query}' in static patterns.")
        results.append("\n**Note**: Set PERPLEXITY_API_KEY environment variable for real-time documentation search.")
        results.append("\nAvailable static patterns:")
        for pattern_name in COMMON_PATTERNS.keys():
            results.append(f"  - {pattern_name}")
        results.append("\nCommon namespaces:")
        results.append(NX_OPEN_NAMESPACES)

    return "\n\n".join(results)
