"""LangChain tool for marking tasks as complete."""

from langchain_core.tools import tool
from typing import Annotated


@tool
def mark_step_completed(
    step_description: Annotated[str, "Description of the step you completed"],
    outcome: Annotated[str, "What was accomplished"]
) -> str:
    """
    Mark a step in the plan as completed and record the outcome.

    Use this tool after successfully completing a step in your plan to:
    - Track progress
    - Record what was accomplished
    - Move to the next step

    Args:
        step_description: Which step was completed
        outcome: What was achieved

    Returns:
        str: Confirmation message
    """
    return f"Step marked complete:\n{step_description}\nOutcome: {outcome}\n\nReady for next step."
