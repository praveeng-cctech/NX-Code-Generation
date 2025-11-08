"""Supervisor graph that coordinates Manager, Planner, Programmer, and Reviewer."""

from typing import Literal, Any
from langgraph.graph import StateGraph, END, START
from packages.shared.src.types import (
    GraphState,
    ManagerGraphState,
    PlannerGraphState,
    ProgrammerGraphState,
    ReviewerGraphState,
)

# Import individual graphs
from ..manager.graph import graph as manager_graph
from ..planner.graph import graph as planner_graph
from ..programmer.graph import graph as programmer_graph
from ..reviewer.graph import graph as reviewer_graph


class SupervisorState(GraphState):
    """Extended state for supervisor coordination."""

    job_id: str
    request_type: str
    stage: str  # Which stage we're in: manager, planner, programmer, reviewer, done
    programmer_revision_count: int  # Track programmer-reviewer feedback loops


async def run_manager(state: SupervisorState, config: dict[str, Any]) -> dict[str, Any]:
    """Run the Manager graph."""
    manager_state: ManagerGraphState = {
        "messages": state.get("messages", []),
        "rules_text": state.get("rules_text", ""),
        "rules": state.get("rules", []),
        "error": state.get("error"),
        "context_notes": state.get("context_notes", []),
        "iteration_history": state.get("iteration_history", []),
        "request_type": state.get("request_type", "generate_code"),
        "job_id": state.get("job_id", ""),
    }

    result = await manager_graph.ainvoke(manager_state, config)

    return {
        **result,
        "stage": "planner",
    }


async def run_planner(state: SupervisorState, config: dict[str, Any]) -> dict[str, Any]:
    """Run the Planner graph."""
    planner_state: PlannerGraphState = {
        "messages": state.get("messages", []),
        "rules_text": state.get("rules_text", ""),
        "rules": state.get("rules", []),
        "error": state.get("error"),
        "context_notes": state.get("context_notes", []),
        "iteration_history": state.get("iteration_history", []),
        "plan": state.get("plan"),
        "plan_approved": state.get("plan_approved", False),
        "plan_change_request": state.get("plan_change_request"),
    }

    result = await planner_graph.ainvoke(planner_state, config)

    return {
        **result,
        "stage": "programmer" if result.get("plan_approved") else "done",
    }


async def run_programmer(state: SupervisorState, config: dict[str, Any]) -> dict[str, Any]:
    """Run the Programmer graph."""
    programmer_state: ProgrammerGraphState = {
        "messages": state.get("messages", []),
        "rules_text": state.get("rules_text", ""),
        "rules": state.get("rules", []),
        "error": state.get("error"),
        "context_notes": state.get("context_notes", []),
        "iteration_history": state.get("iteration_history", []),
        "plan": state.get("plan"),
        "generated_code": state.get("generated_code"),
        "iteration": state.get("iteration", 0),
        "max_iterations": state.get("max_iterations", 5),
        "needs_help": state.get("needs_help", False),
        "help_request": state.get("help_request"),
        "validation_errors": state.get("validation_errors", []),
    }

    result = await programmer_graph.ainvoke(programmer_state, config)

    return {
        **result,
        "stage": "reviewer" if result.get("generated_code") else "done",
    }


async def run_reviewer(state: SupervisorState, config: dict[str, Any]) -> dict[str, Any]:
    """Run the Reviewer graph."""
    reviewer_state: ReviewerGraphState = {
        "messages": state.get("messages", []),
        "rules_text": state.get("rules_text", ""),
        "rules": state.get("rules", []),
        "error": state.get("error"),
        "context_notes": state.get("context_notes", []),
        "iteration_history": state.get("iteration_history", []),
        "generated_code": state.get("generated_code"),
        "review_feedback": state.get("review_feedback"),
        "approved": state.get("approved", False),
        "review_count": state.get("review_count", 0),
        "needs_revision": state.get("needs_revision", False),
    }

    result = await reviewer_graph.ainvoke(reviewer_state, config)

    # Determine next stage
    if result.get("needs_revision"):
        # Send back to programmer
        next_stage = "programmer"
        revision_count = state.get("programmer_revision_count", 0) + 1
    else:
        # Done
        next_stage = "done"
        revision_count = state.get("programmer_revision_count", 0)

    return {
        **result,
        "stage": next_stage,
        "programmer_revision_count": revision_count,
    }


def route_supervisor(state: SupervisorState) -> Literal["run_manager", "run_planner", "run_programmer", "run_reviewer", "END"]:
    """
    Route to the appropriate agent based on current stage.

    This is the KEY to agentic behavior - dynamic routing based on state!
    """
    stage = state.get("stage", "manager")

    if stage == "manager":
        return "run_manager"
    elif stage == "planner":
        return "run_planner"
    elif stage == "programmer":
        return "run_programmer"
    elif stage == "reviewer":
        return "run_reviewer"
    else:  # done or error
        return END


# Create the supervisor workflow
workflow = StateGraph(SupervisorState)

# Add nodes for each agent
workflow.add_node("run_manager", run_manager)
workflow.add_node("run_planner", run_planner)
workflow.add_node("run_programmer", run_programmer)
workflow.add_node("run_reviewer", run_reviewer)

# Start with manager
workflow.add_edge(START, "run_manager")

# Add conditional routing from each agent
workflow.add_conditional_edges(
    "run_manager",
    route_supervisor,
    {
        "run_manager": "run_manager",
        "run_planner": "run_planner",
        "run_programmer": "run_programmer",
        "run_reviewer": "run_reviewer",
        "END": END,
    },
)

workflow.add_conditional_edges(
    "run_planner",
    route_supervisor,
    {
        "run_manager": "run_manager",
        "run_planner": "run_planner",
        "run_programmer": "run_programmer",
        "run_reviewer": "run_reviewer",
        "END": END,
    },
)

workflow.add_conditional_edges(
    "run_programmer",
    route_supervisor,
    {
        "run_manager": "run_manager",
        "run_planner": "run_planner",
        "run_programmer": "run_programmer",
        "run_reviewer": "run_reviewer",
        "END": END,
    },
)

workflow.add_conditional_edges(
    "run_reviewer",
    route_supervisor,
    {
        "run_manager": "run_manager",
        "run_planner": "run_planner",
        "run_programmer": "run_programmer",  # FEEDBACK LOOP!
        "run_reviewer": "run_reviewer",
        "END": END,
    },
)

# Compile the graph
graph = workflow.compile()
graph.name = "NX Code Generator - Supervisor (Agentic)"
