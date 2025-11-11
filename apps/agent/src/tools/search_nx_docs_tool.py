"""LangChain tool for searching NX Open documentation using Perplexity API."""

from langchain_core.tools import tool
from typing import Annotated
import os
import requests


@tool
def search_nx_docs(query: str) -> str:
    """
    Search NX Open API documentation using Perplexity AI.
    
    Optimized for property access and parameter retrieval patterns.
    Use this when you need to find how to:
    - Read/access properties from existing features
    - Retrieve parameters or attributes
    - Inspect feature data
    
    Args:
        query: What to search for in NX Open documentation
               (e.g., "how to get bend radius property", "access bend parameters")

    Returns:
        Relevant NX Open API information focused on property access patterns
    """
    # Log tool invocation
    print(f"[TOOL] search_nx_docs called with query: '{query}'")
    
    # Enhance query for property access patterns
    enhanced_query = _enhance_query_for_property_access(query)
    print(f"[TOOL] Enhanced query: '{enhanced_query}'")
    
    # Check for Perplexity API key
    perplexity_api_key = os.getenv("PERPLEXITY_API_KEY")
    
    if not perplexity_api_key or perplexity_api_key == "your_perplexity_api_key_here":
        print("[TOOL] WARNING: PERPLEXITY_API_KEY not set, falling back to static patterns")
        return _fallback_search(query)
    
    try:
        # Use Perplexity API for real-time search
        result = _search_with_perplexity(enhanced_query, perplexity_api_key)
        print(f"[TOOL] Perplexity search successful (result length: {len(result)} chars)")
        return result
    except Exception as e:
        print(f"[TOOL] Perplexity search failed: {e}, falling back to static patterns")
        return _fallback_search(query)


def _search_with_perplexity(query: str, api_key: str) -> str:
    """Search using Perplexity API with enhanced focus on property access."""
    
    # Construct focused prompt for NX Open API property access
    search_prompt = f"""Search for Siemens NX Open API documentation about: {query}

IMPORTANT: Focus on READING/ACCESSING properties from existing features, not creating new features.

Please provide:
1. The correct C# class and namespace to use
2. Specific PROPERTIES or GETTER methods to ACCESS the data (not creation methods)
3. A complete, working C# code example showing how to READ/ACCESS properties
4. Any important considerations or common mistakes

Focus on official Siemens NX Open API documentation and working property access examples."""

    url = "https://api.perplexity.ai/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "sonar-pro",  # Use pro model for better results
        "messages": [
            {
                "role": "system",
                "content": """You are an expert in Siemens NX Open API with focus on PROPERTY ACCESS patterns.

CRITICAL: Prioritize how to READ/ACCESS properties from existing features, NOT how to create features.

When answering:
1. Show property names, getters, and attribute access patterns FIRST
2. Provide complete property access examples, not creation workflows
3. For each property, explain how to READ it from an existing feature
4. Use the official NX Open managed API

Always provide:
- Correct C# namespace and class
- Property access code (getters, not setters)
- Complete working examples for READING data
- Important notes and best practices
- Common pitfalls when accessing feature properties"""
            },
            {
                "role": "user",
                "content": search_prompt
            }
        ],
        "temperature": 0.2,
        "max_tokens": 2000
    }
    
    # Retry logic: try twice with increased timeout
    max_attempts = 2
    timeout_seconds = 60  # Increased from 30s to 60s

    for attempt in range(max_attempts):
        try:
            print(f"[TOOL] Perplexity API attempt {attempt + 1}/{max_attempts} (timeout={timeout_seconds}s)")
            response = requests.post(url, json=payload, headers=headers, timeout=timeout_seconds)
            response.raise_for_status()
            result = response.json()
            break  # Success, exit retry loop
        except requests.exceptions.Timeout as e:
            if attempt < max_attempts - 1:
                print(f"[TOOL] Attempt {attempt + 1} timed out, retrying...")
                continue
            else:
                print(f"[TOOL] All attempts timed out")
                raise  # Re-raise the last timeout exception
        except requests.exceptions.RequestException as e:
            print(f"[TOOL] Request failed: {e}")
            raise  # Don't retry on other errors
    
    # Print the full Perplexity API response
    print("\n" + "="*80)
    print("[PERPLEXITY API RESPONSE]")
    print("="*80)
    import json
    print(json.dumps(result, indent=2))
    print("="*80 + "\n")
    
    content = result["choices"][0]["message"]["content"]
    
    # Add source attribution
    citations = result.get("citations", [])
    if citations:
        content += "\n\n**Sources:**\n"
        for i, citation in enumerate(citations[:3], 1):
            content += f"{i}. {citation}\n"
    
    return content


def _enhance_query_for_property_access(query: str) -> str:
    """Enhance queries to focus on reading properties, not creating features."""

    # Keywords that indicate property access intent
    property_keywords = [
        "get", "retrieve", "access", "read", "property",
        "attribute", "parameter", "inspect", "extract", "obtain"
    ]

    # Check if query already has property access intent
    has_property_intent = any(kw in query.lower() for kw in property_keywords)

    query_lower = query.lower()

    # Special handling for common missing property patterns
    if "material thickness" in query_lower or "thickness" in query_lower:
        return (f"{query} - How to get sheet metal body thickness in NX Open C#. "
                f"NOT bend radius. Access via Part.Bodies, cast to SheetMetalBody, "
                f"use GetThickness() or BodyThickness property. "
                f"Include both managed API (NXOpen.Features.SheetMetal) and UF API approaches. "
                f"Complete working C# example.")

    if "bend height" in query_lower or "flange height" in query_lower:
        return (f"{query} - How to measure bend flange height in NX Open C#. "
                f"Since FlangeBend doesn't have a Height property, show how to: "
                f"1) Access bend feature faces, 2) Measure face geometry, "
                f"3) Use UF_MODL functions if needed. "
                f"Complete C# working example with actual measurements.")

    if "outside dimension" in query_lower:
        return (f"{query} - How to check if sheet metal bend uses outside dimensions in NX Open C#. "
                f"Check BendOptions, FormingMethod properties, or BendAllowance settings. "
                f"Include UF_SMD functions if managed API doesn't expose this. "
                f"Complete C# example.")

    if "surface length" in query_lower or "bend length" in query_lower:
        return (f"{query} - How to get bend or surface length in NX Open C#. "
                f"Access via face.GetBody(), measure curves or edges. "
                f"Use NXOpen.UF.UFModl or NXOpen.UF.UFEval for measurements. "
                f"Complete C# example with actual measurement code.")

    if not has_property_intent:
        # Add property access context based on query content
        if "bend" in query_lower:
            return (f"{query} - how to read properties and parameters from existing bend features, "
                   f"including InnerRadius, Angle, material thickness, bend height. "
                   f"Show both managed API and UF API approaches. "
                   f"If property not available in managed API, show UF API alternative. "
                   f"C# examples for property access, NOT feature creation.")
        elif "feature" in query_lower or "sheet" in query_lower:
            return (f"{query} - how to access properties and attributes from existing features. "
                   f"Show property getters and UF API methods. "
                   f"If direct property doesn't exist, show measurement/calculation approach. "
                   f"C# examples for reading data, not creating.")
        else:
            return f"{query} - NX Open API property access and parameter retrieval. Include UF API if managed API insufficient. C# code examples."

    # Query already has good intent, add specificity
    return f"{query} NX Open C# property access code examples. Include both managed and UF API approaches."


def _fallback_search(query: str) -> str:
    """Fallback to static patterns when Perplexity API is not available."""
    # Import here to avoid circular imports and use correct path
    from utils.nx_open_reference import COMMON_PATTERNS, NX_OPEN_NAMESPACES
    from utils.nx_open_knowledge import (
        NX_OPEN_LIMITATIONS,
        PROPERTY_ACCESS_PATTERNS,
        suggest_alternative_approach
    )

    query_lower = query.lower()
    results = []

    # First, check if query matches a known limitation
    limitation_keywords = {
        "material thickness": "material_thickness",
        "thickness": "material_thickness",
        "bend height": "bend_height",
        "flange height": "bend_height",
        "outside dimension": "outside_dimensions_flag",
        "surface length": "surface_length",
        "bend length": "surface_length",
        "minimum recommended height": "minimum_recommended_height"
    }

    for keyword, limitation_key in limitation_keywords.items():
        if keyword in query_lower:
            suggestion = suggest_alternative_approach(limitation_key)
            results.append(f"**Known API Limitation Found:**\n{suggestion}")

            # Add the code example from limitations
            limitation = NX_OPEN_LIMITATIONS.get(limitation_key, {})
            if "workaround" in limitation and "code_example" in limitation["workaround"]:
                results.append(f"\n**Workaround Code:**```csharp{limitation['workaround']['code_example']}```")

            break  # Found a match, don't search further

    # Also search common patterns
    for pattern_name, pattern_code in COMMON_PATTERNS.items():
        if any(term in pattern_name.lower() or term in pattern_code.lower()
               for term in query_lower.split()):
            results.append(f"\n**Pattern: {pattern_name}**\n```csharp\n{pattern_code}\n```")

    # If still no results, provide general guidance
    if not results:
        results.append(f"⚠️ No exact matches found for '{query}' in static patterns or knowledge base.")
        results.append("\n**Note**: Set PERPLEXITY_API_KEY environment variable for real-time documentation search.")

        # Suggest relevant property access patterns based on query
        if "bend" in query_lower or "sheet metal" in query_lower:
            results.append("\n**Suggested Pattern: Accessing SheetMetalBody**")
            results.append(f"```csharp{PROPERTY_ACCESS_PATTERNS.get('accessing_sheet_metal_body', '')}```")

        results.append("\nAvailable static patterns:")
        for pattern_name in COMMON_PATTERNS.keys():
            results.append(f"  - {pattern_name}")
        results.append("\nCommon namespaces:")
        results.append(NX_OPEN_NAMESPACES)

    return "\n\n".join(results)
