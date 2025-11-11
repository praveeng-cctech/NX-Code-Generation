"""Supervisor graph that coordinates Manager, Planner, Programmer, and Reviewer."""

from typing import Literal, Any, Optional
from langgraph.graph import StateGraph, END, START
from packages.shared.src.types import (
    GraphState,
    PlannerGraphState,
    ProgrammerGraphState,
    ReviewerGraphState,
)

# Import individual graphs (no longer using manager)
from ..planner.graph import graph as planner_graph
from ..programmer.graph import graph as programmer_graph
from ..reviewer.graph import graph as reviewer_graph


class SupervisorState(GraphState):
    """Extended state for supervisor coordination."""

    job_id: str
    request_type: str
    stage: str  # Which stage we're in: init, planner, programmer, reviewer, done
    programmer_revision_count: int  # Track programmer-reviewer feedback loops
    
    # Add all fields that need to be passed between stages
    plan: Optional[Any]  # CodeGenerationPlan from planner
    plan_approved: bool
    generated_code: Optional[Any]  # GeneratedCode from programmer
    review_feedback: Optional[Any]  # ReviewFeedback from reviewer
    needs_revision: bool
    iteration: int
    max_iterations: int
    validation_errors: list[str]
    graph_ticks: int
    max_graph_ticks: int


async def initialize_workflow(state: SupervisorState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Initialize workflow by parsing rules and setting up job."""
    if config is None:
        config = {}

    # Global tick guard
    graph_ticks = state.get("graph_ticks", 0) + 1
    max_graph_ticks = state.get("max_graph_ticks", 50)
    if graph_ticks > max_graph_ticks:
        print(f"[SUPERVISOR] ABORT: max_graph_ticks exceeded ({graph_ticks} > {max_graph_ticks})")
        return {"error": "Max graph ticks exceeded", "stage": "done", "graph_ticks": graph_ticks}

    rules_text = state.get("rules_text", "")
    if not rules_text:
        return {"error": "No rules provided", "stage": "done", "graph_ticks": graph_ticks}

    # Parse rules
    from packages.shared.src.types import ValidationRule
    rules = []
    for i, line in enumerate(rules_text.strip().split("\n")):
        line = line.strip()
        if line and not line.startswith("#"):
            rules.append(ValidationRule(id=f"rule_{i+1}", content=line))

    print(f"[SUPERVISOR] initialize_workflow: job={state.get('job_id')} parsed {len(rules)} rules ticks={graph_ticks}/{max_graph_ticks}")

    return {
        "rules": rules,
        "stage": "planner",
        "graph_ticks": graph_ticks,
    }


async def run_planner(state: SupervisorState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Run the Planner graph."""
    if config is None:
        config = {}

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

    # Global tick guard
    graph_ticks = state.get("graph_ticks", 0) + 1
    max_graph_ticks = state.get("max_graph_ticks", 50)
    if graph_ticks > max_graph_ticks:
        print(f"[SUPERVISOR] ABORT: max_graph_ticks exceeded ({graph_ticks} > {max_graph_ticks})")
        return {"error": "Max graph ticks exceeded", "stage": "done", "graph_ticks": graph_ticks}

    result = await planner_graph.ainvoke(planner_state, config)
    plan_obj = result.get('plan')
    plan_strategy = getattr(plan_obj, "strategy", None) if plan_obj else None
    print(f"[SUPERVISOR] run_planner -> plan_keys={list(result.keys())} plan_approved={result.get('plan_approved')} plan_created={bool(plan_obj)} strategy={plan_strategy} ticks={graph_ticks}/{max_graph_ticks}")
    return {
        **result,
        "stage": "programmer" if result.get("plan_approved") else "done",
        "graph_ticks": graph_ticks,
    }


async def run_programmer(state: SupervisorState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Run the Programmer graph."""
    if config is None:
        config = {}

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

    # Global tick guard
    graph_ticks = state.get("graph_ticks", 0) + 1
    max_graph_ticks = state.get("max_graph_ticks", 50)
    if graph_ticks > max_graph_ticks:
        print(f"[SUPERVISOR] ABORT: max_graph_ticks exceeded ({graph_ticks} > {max_graph_ticks})")
        return {"error": "Max graph ticks exceeded", "stage": "done", "graph_ticks": graph_ticks}

    # Debug: check if plan is in supervisor state
    plan = state.get("plan")
    plan_strategy = getattr(plan, "strategy", None) if plan else None
    print(f"[SUPERVISOR] run_programmer ENTRY: plan_in_state={bool(plan)} strategy={plan_strategy} ticks={graph_ticks}/{max_graph_ticks}")

    result = await programmer_graph.ainvoke(programmer_state, config)
    print(f"[SUPERVISOR] run_programmer -> keys={list(result.keys())} generated_code_present={bool(result.get('generated_code'))} ticks={graph_ticks}/{max_graph_ticks}")
    return {
        **result,
        "stage": "reviewer" if result.get("generated_code") else "done",
        "graph_ticks": graph_ticks,
    }


async def run_reviewer(state: SupervisorState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Run the Reviewer graph."""
    if config is None:
        config = {}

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

    # Global tick guard
    graph_ticks = state.get("graph_ticks", 0) + 1
    max_graph_ticks = state.get("max_graph_ticks", 50)
    if graph_ticks > max_graph_ticks:
        print(f"[SUPERVISOR] ABORT: max_graph_ticks exceeded ({graph_ticks} > {max_graph_ticks})")
        return {"error": "Max graph ticks exceeded", "stage": "done", "graph_ticks": graph_ticks}

    result = await reviewer_graph.ainvoke(reviewer_state, config)
    review_fb = result.get('review_feedback')
    approved = getattr(review_fb, 'approved', None) if review_fb else None
    issues_count = len(getattr(review_fb, 'issues', [])) if review_fb else 0
    print(f"[SUPERVISOR] run_reviewer -> keys={list(result.keys())} approved={approved} issues={issues_count} needs_revision={result.get('needs_revision')} ticks={graph_ticks}/{max_graph_ticks}")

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
        "graph_ticks": graph_ticks,
    }


def route_supervisor(state: SupervisorState) -> Literal["initialize_workflow", "run_planner", "run_programmer", "run_reviewer", "done"]:
    """
    Route to the appropriate agent based on current stage.

    This is the KEY to agentic behavior - dynamic routing based on state!
    """
    stage = state.get("stage", "init")

    if stage == "init":
        return "initialize_workflow"
    elif stage == "planner":
        return "run_planner"
    elif stage == "programmer":
        return "run_programmer"
    elif stage == "reviewer":
        return "run_reviewer"
    else:  # done or error
        return "done"


# Create the supervisor workflow
workflow = StateGraph(SupervisorState)

# Add nodes for each stage
workflow.add_node("initialize_workflow", initialize_workflow)
workflow.add_node("run_planner", run_planner)
workflow.add_node("run_programmer", run_programmer)
workflow.add_node("run_reviewer", run_reviewer)

# Start with initialization
workflow.add_edge(START, "initialize_workflow")

# Add conditional routing from each stage
workflow.add_conditional_edges(
    "initialize_workflow",
    route_supervisor,
    {
        "initialize_workflow": "initialize_workflow",
        "run_planner": "run_planner",
        "run_programmer": "run_programmer",
        "run_reviewer": "run_reviewer",
        "done": END,
    },
)

workflow.add_conditional_edges(
    "run_planner",
    route_supervisor,
    {
        "initialize_workflow": "initialize_workflow",
        "run_planner": "run_planner",
        "run_programmer": "run_programmer",
        "run_reviewer": "run_reviewer",
        "done": END,
    },
)

workflow.add_conditional_edges(
    "run_programmer",
    route_supervisor,
    {
        "initialize_workflow": "initialize_workflow",
        "run_planner": "run_planner",
        "run_programmer": "run_programmer",
        "run_reviewer": "run_reviewer",
        "done": END,
    },
)

workflow.add_conditional_edges(
    "run_reviewer",
    route_supervisor,
    {
        "initialize_workflow": "initialize_workflow",
        "run_planner": "run_planner",
        "run_programmer": "run_programmer",  # FEEDBACK LOOP!
        "run_reviewer": "run_reviewer",
        "done": END,
    },
)

# Compile the graph
graph = workflow.compile()
graph.name = "NX Code Generator - Supervisor (Agentic)"
