"""LangChain tool for requesting human help."""

from langchain_core.tools import tool
from typing import Annotated


@tool
def request_help(
    reason: Annotated[str, "Explanation of why you need human help"],
    question: Annotated[str, "Specific question or guidance you need"]
) -> str:
    """
    Request help from a human when you're stuck or uncertain.

    Use this tool when:
    - You're unsure about the correct NX Open API to use
    - The validation rules are ambiguous or contradictory
    - You've tried multiple approaches and none work
    - You need domain expertise about Siemens NX

    Args:
        reason: Why you need help
        question: What specific guidance you need

    Returns:
        str: Acknowledgment (will trigger human interrupt mechanism)
    """
    # Log tool invocation
    print(f"[TOOL] request_help called - Reason: {reason[:50]}...")
    
    return f"Help request submitted:\nReason: {reason}\nQuestion: {question}\n\nWaiting for human response..."
