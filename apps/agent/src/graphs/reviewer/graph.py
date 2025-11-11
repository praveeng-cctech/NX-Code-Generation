"""Reviewer graph definition with conditional routing."""

from typing import Literal
from langgraph.graph import StateGraph, END, START
from packages.shared.src.types import ReviewerGraphState
from .nodes import review_code, prepare_revision_request, finalize_code


def route_after_review(state: ReviewerGraphState) -> Literal["prepare_revision_request", "finalize_code"]:
    """
    Route based on review results.

    Returns:
        - "prepare_revision_request" if code needs revision (feedback loop to programmer)
        - "finalize_code" if code is approved or max reviews reached
    """
    needs_revision = state.get("needs_revision", False)
    review_count = state.get("review_count", 0)
    max_reviews = 5  # Limit review iterations

    # If approved or too many reviews, finalize
    if not needs_revision or review_count >= max_reviews:
        return "finalize_code"

    # Otherwise, send back for revision
    return "prepare_revision_request"


def route_after_revision_request(state: ReviewerGraphState) -> Literal["END"]:
    """
    After preparing revision request, end the reviewer graph.
    The supervisor will route back to programmer.

    Returns:
        - END (supervisor handles routing to programmer)
    """
    return END


# Create the reviewer workflow
workflow = StateGraph(ReviewerGraphState)

# Add nodes
workflow.add_node("review_code", review_code)
workflow.add_node("prepare_revision_request", prepare_revision_request)
workflow.add_node("finalize_code", finalize_code)

# Add conditional edges
workflow.add_edge(START, "review_code")

workflow.add_conditional_edges(
    "review_code",
    route_after_review,
    {
        "prepare_revision_request": "prepare_revision_request",
        "finalize_code": "finalize_code",
    },
)

# Revision request ends here - supervisor will handle routing back to programmer
workflow.add_edge("prepare_revision_request", END)

# Finalized code also ends the review process
workflow.add_edge("finalize_code", END)

# Compile the graph
graph = workflow.compile()
graph.name = "NX Code Generator - Reviewer (Agentic)"
