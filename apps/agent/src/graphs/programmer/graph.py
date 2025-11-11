"""Programmer graph definition with conditional edges and feedback loops."""

from typing import Literal
from langgraph.graph import StateGraph, END, START
from packages.shared.src.types import ProgrammerGraphState
from .nodes import (
    generate_action,
    extract_code,
    check_iteration_limit,
    handle_tool_response,
)
from ..shared.diagnose_error import diagnose_error


def route_after_generate(state: ProgrammerGraphState) -> Literal["handle_tool_response", "extract_code", "diagnose_error"]:
    """
    Route based on what happened during code generation.

    Returns:
        - "handle_tool_response" if tools were called
        - "extract_code" if code was generated
        - "diagnose_error" if there was an error
    """
    if state.get("error"):
        return "diagnose_error"

    messages = state.get("messages", [])

    # Check if last message contains tool calls
    if messages:
        last_msg = messages[-1]
        if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
            return "handle_tool_response"

    # Otherwise try to extract code
    return "extract_code"


def route_after_tool_response(state: ProgrammerGraphState) -> Literal["request_help_interrupt", "generate_action", "extract_code"]:
    """
    Route based on tool response results.

    Returns:
        - "request_help_interrupt" if help was requested
        - "extract_code" if code is ready
        - "generate_action" to continue working
    """
    if state.get("needs_help"):
        return "request_help_interrupt"

    # If we have generated code and no validation errors, extract it
    if state.get("generated_code") and not state.get("validation_errors"):
        return "extract_code"

    # Continue generating/fixing
    return "generate_action"


def route_after_extract(state: ProgrammerGraphState) -> Literal["check_iteration_limit", "diagnose_error"]:
    """
    Route after code extraction.

    Returns:
        - "diagnose_error" if extraction failed
        - "check_iteration_limit" to proceed
    """
    if state.get("error") or state.get("validation_errors"):
        return "diagnose_error"

    return "check_iteration_limit"


def route_after_iteration_check(state: ProgrammerGraphState) -> Literal["done", "generate_action"]:
    """
    Route after checking iteration limit.

    Returns:
        - END if max iterations reached or code is good
        - "generate_action" to continue improving
    """
    iteration = state.get("iteration", 0)
    max_iterations = state.get("max_iterations", 5)

    # If we've hit the limit, end
    if iteration >= max_iterations:
        return "done"

    # If we have good code with no errors, end (use 'done' sentinel to map to END)
    if state.get("generated_code") and not state.get("validation_errors") and not state.get("error"):
        return "done"

    # Otherwise continue
    return "generate_action"


def route_after_diagnosis(state: ProgrammerGraphState) -> Literal["generate_action", "request_help_interrupt", "done"]:
    """
    Route after error diagnosis.

    Returns:
        - "request_help_interrupt" if we should ask for help
        - "generate_action" to try again with diagnosis
        - END if we've tried too many times
    """
    iteration = state.get("iteration", 0)
    max_iterations = state.get("max_iterations", 5)

    # If we've tried too many times, consider asking for help or ending
    if iteration >= max_iterations - 1:
        if state.get("needs_help"):
            return "request_help_interrupt"
        return "done"

    # Try again with the diagnosis
    return "generate_action"


async def request_help_interrupt(state: ProgrammerGraphState, config: dict) -> dict:
    """Handle human help request (placeholder for interrupt mechanism)."""
    help_request = state.get("help_request", "Need assistance")

    return {
        "messages": [
            {
                "role": "assistant",
                "content": f"🆘 Help requested: {help_request}\n\nThis would trigger a human interrupt in production."
            }
        ],
        "needs_help": False,  # Clear the flag
    }


# Create the programmer workflow
workflow = StateGraph(ProgrammerGraphState)

# Add nodes
workflow.add_node("generate_action", generate_action)
workflow.add_node("handle_tool_response", handle_tool_response)
workflow.add_node("extract_code", extract_code)
workflow.add_node("check_iteration_limit", check_iteration_limit)
workflow.add_node("diagnose_error", diagnose_error)
workflow.add_node("request_help_interrupt", request_help_interrupt)

# Add conditional edges for agentic routing
workflow.add_edge(START, "generate_action")

workflow.add_conditional_edges(
    "generate_action",
    route_after_generate,
    {
        "handle_tool_response": "handle_tool_response",
        "extract_code": "extract_code",
        "diagnose_error": "diagnose_error",
    },
)

workflow.add_conditional_edges(
    "handle_tool_response",
    route_after_tool_response,
    {
        "request_help_interrupt": "request_help_interrupt",
        "extract_code": "extract_code",
        "generate_action": "generate_action",  # Feedback loop!
    },
)

workflow.add_conditional_edges(
    "extract_code",
    route_after_extract,
    {
        "check_iteration_limit": "check_iteration_limit",
        "diagnose_error": "diagnose_error",
    },
)

workflow.add_conditional_edges(
    "check_iteration_limit",
    route_after_iteration_check,
    {
        "done": END,
        "generate_action": "generate_action",  # Feedback loop!
    },
)

workflow.add_conditional_edges(
    "diagnose_error",
    route_after_diagnosis,
    {
        "generate_action": "generate_action",  # Feedback loop!
        "request_help_interrupt": "request_help_interrupt",
        "done": END,
    },
)

workflow.add_edge("request_help_interrupt", END)

# Compile the graph
graph = workflow.compile()
graph.name = "NX Code Generator - Programmer (Agentic)"
