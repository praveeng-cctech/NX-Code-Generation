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

# Import issue tracking utilities
from utils.issue_tracker import IssueTracker, compare_issues_with_embeddings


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

    # Human-in-the-loop tracking
    previous_issues: Optional[list[str]]  # Track issues from previous review
    stuck_count: int  # How many times same issues appeared
    issue_tracker: Optional[Any]  # IssueTracker instance for advanced stuck detection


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
    current_issues = getattr(review_fb, 'issues', []) if review_fb else []
    print(f"[SUPERVISOR] run_reviewer -> keys={list(result.keys())} approved={approved} issues={issues_count} needs_revision={result.get('needs_revision')} ticks={graph_ticks}/{max_graph_ticks}")

    # CRITICAL: Enhanced stuck detection with multi-layered approach
    previous_issues = state.get("previous_issues", [])
    stuck_count = state.get("stuck_count", 0)
    issue_tracker = state.get("issue_tracker")

    # Initialize issue tracker if not exists
    if issue_tracker is None:
        issue_tracker = IssueTracker()

    # Track current issues in history
    review_count = state.get("review_count", 0)
    for issue in current_issues:
        issue_tracker.add_issue(issue, review_count)

    # Multi-layered similarity detection
    if current_issues and previous_issues:
        # Method 1: Embedding-based semantic similarity (primary)
        try:
            embedding_similar_count, embedding_pairs = compare_issues_with_embeddings(
                current_issues,
                previous_issues,
                similarity_threshold=0.85
            )
            embedding_ratio = embedding_similar_count / len(current_issues) if current_issues else 0

            print(f"[SUPERVISOR] EMBEDDING SIMILARITY: {embedding_similar_count}/{len(current_issues)} issues similar (ratio={embedding_ratio:.2f})")
            if embedding_pairs:
                for curr, prev, score in embedding_pairs[:2]:  # Show first 2
                    print(f"  - Match (score={score:.3f}):")
                    print(f"    Current: {curr[:80]}...")
                    print(f"    Previous: {prev[:80]}...")
        except Exception as e:
            print(f"[SUPERVISOR] Embedding similarity failed: {e}, falling back to fingerprint method")
            embedding_similar_count = 0
            embedding_ratio = 0

        # Method 2: Fingerprint-based technical term matching (fallback/supplement)
        fingerprint_result = issue_tracker.detect_recurring_pattern(
            current_issues,
            review_count,
            similarity_threshold=0.6
        )
        fingerprint_ratio = fingerprint_result['recurring_ratio']

        print(f"[SUPERVISOR] FINGERPRINT SIMILARITY: {fingerprint_result['recurring_count']}/{len(current_issues)} issues recurring (ratio={fingerprint_ratio:.2f})")
        if fingerprint_result['similar_pairs']:
            for curr, prev, score, prev_iter in fingerprint_result['similar_pairs'][:2]:
                print(f"  - Match (score={score:.3f}, from iteration {prev_iter}):")
                print(f"    Current: {curr[:80]}...")
                print(f"    Previous: {prev[:80]}...")

        # Method 3: Simple substring matching (legacy fallback)
        substring_similar = sum(1 for issue in current_issues if any(issue[:50] in prev[:50] or prev[:50] in issue[:50] for prev in previous_issues))
        substring_ratio = substring_similar / len(current_issues) if current_issues else 0

        print(f"[SUPERVISOR] SUBSTRING SIMILARITY: {substring_similar}/{len(current_issues)} issues similar (ratio={substring_ratio:.2f})")

        # Decision logic: Use best available method
        # Priority: Embeddings > Fingerprint > Substring
        if embedding_similar_count > 0:
            similar_ratio = embedding_ratio
            detection_method = "embeddings"
        elif fingerprint_result['recurring_count'] > 0:
            similar_ratio = fingerprint_ratio
            detection_method = "fingerprint"
        else:
            similar_ratio = substring_ratio
            detection_method = "substring"

        # Enhanced threshold logic:
        # - ≥60% similar → stuck++
        # - 30-59% similar → keep stuck_count (partial progress, don't reset)
        # - <30% similar → reset to 0 (significant progress)
        if similar_ratio >= 0.6:
            stuck_count += 1
            print(f"[SUPERVISOR] STUCK DETECTION ({detection_method}): {similar_ratio:.1%} issues unchanged, stuck_count={stuck_count}")
        elif similar_ratio >= 0.3:
            # Keep current stuck_count (don't reward minor changes)
            print(f"[SUPERVISOR] PARTIAL PROGRESS ({detection_method}): {similar_ratio:.1%} issues similar, stuck_count={stuck_count} (unchanged)")
        else:
            # Significant progress, reset
            old_stuck_count = stuck_count
            stuck_count = 0
            print(f"[SUPERVISOR] GOOD PROGRESS ({detection_method}): {similar_ratio:.1%} similar, stuck_count reset ({old_stuck_count}→0)")
    else:
        stuck_count = 0

    # If stuck for 2+ cycles, trigger human-in-the-loop
    if stuck_count >= 2 and result.get("needs_revision"):
        print(f"[SUPERVISOR] TRIGGERING HUMAN-IN-THE-LOOP: Stuck after {stuck_count} cycles with recurring issues")
        context_notes = state.get("context_notes", [])

        # Add detailed stuck alert with issue tracker summary
        stuck_alert = [f"🚨 STUCK ALERT: Same issues recurring for {stuck_count} review cycles."]
        stuck_alert.append(f"\nRecurring issues:")
        stuck_alert.extend([f"- {issue}" for issue in current_issues[:3]])
        if len(current_issues) > 3:
            stuck_alert.append(f"... and {len(current_issues) - 3} more")

        # Add issue tracker history summary
        stuck_alert.append(f"\n{issue_tracker.get_history_summary()}")

        context_notes.append("\n".join(stuck_alert))

        # Force approval to exit loop, but mark as needs manual review
        next_stage = "done"
        revision_count = state.get("programmer_revision_count", 0)

        return {
            **result,
            "stage": next_stage,
            "programmer_revision_count": revision_count,
            "graph_ticks": graph_ticks,
            "context_notes": context_notes,
            "approved": False,  # Mark as not approved
            "error": f"System stuck after {stuck_count} review cycles. Manual review required.",
            "previous_issues": current_issues,
            "stuck_count": stuck_count,
            "issue_tracker": issue_tracker,
        }

    # Determine next stage (normal flow)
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
        "previous_issues": current_issues if current_issues else previous_issues,
        "stuck_count": stuck_count,
        "issue_tracker": issue_tracker,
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
