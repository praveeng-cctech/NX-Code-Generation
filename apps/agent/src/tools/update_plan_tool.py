"""LangChain tool for updating the code generation plan."""

from langchain_core.tools import tool
from typing import Annotated


@tool
def update_plan(
    reasoning: Annotated[str, "Your reasoning for why the plan needs to be updated"],
    updates: Annotated[str, "Description of the changes you want to make to the plan"]
) -> str:
    """
    Update the code generation plan when you realize changes are needed.

    Use this tool when you discover that:
    - The current plan is missing important steps
    - Some steps are in the wrong order
    - Additional NX Open APIs are needed
    - The validation approach needs to change

    Args:
        reasoning: Explain why the plan needs updating
        updates: Describe what changes to make

    Returns:
        str: Confirmation message (actual plan update happens via state management)
    """
    return f"Plan update request recorded:\nReasoning: {reasoning}\nUpdates: {updates}\n\nThe planner will incorporate these changes."
