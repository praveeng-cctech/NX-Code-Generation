"""Manager graph nodes with dynamic routing."""

from typing import Any
from langchain_core.messages import HumanMessage, AIMessage
from packages.shared.src.types import ManagerGraphState, ValidationRule, SessionInfo
from utils.session_manager import (
    create_planner_session,
    create_programmer_session,
    create_reviewer_session,
    simulate_graph_execution,
    session_manager
)
from datetime import datetime
import uuid
import re


async def initialize_request(
    state: ManagerGraphState, config: dict[str, Any] = None
) -> dict[str, Any]:
    """Initialize the code generation request."""
    if config is None:
        config = {}

    # Parse rules from text
    rules_text = state.get("rules_text", "")

    if not rules_text:
        return {
            "error": "No rules provided",
            "messages": [HumanMessage(content="Error: No validation rules provided")],
        }

    # Parse rules (simple line-based parsing for now)
    rules = []
    for i, line in enumerate(rules_text.strip().split("\n")):
        line = line.strip()
        if line and not line.startswith("#"):
            rules.append(
                ValidationRule(
                    id=f"rule_{i+1}",
                    content=line,
                )
            )

    # Generate job ID if not present
    job_id = state.get("job_id") or str(uuid.uuid4())

    return {
        "rules": rules,
        "job_id": job_id,
        "messages": [
            HumanMessage(
                content=f"Processing {len(rules)} validation rules for code generation."
            )
        ],
    }


async def classify_request(state: ManagerGraphState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Classify incoming request and set request type."""
    if config is None:
        config = {}
    if config is None:
        config = {}

    messages = state.get("messages", [])
    if not messages:
        return {"request_type": "generate_code"}

    last_message = messages[-1].content.lower() if hasattr(messages[-1], 'content') else ""

    # Simple classification logic
    if any(keyword in last_message for keyword in ["status", "progress", "what's happening"]):
        request_type = "status"
    elif any(keyword in last_message for keyword in ["change", "update", "modify"]) and "rule" in last_message:
        request_type = "update_rules"
    elif "resume" in last_message or "continue" in last_message:
        request_type = "resume_session"
    else:
        request_type = "generate_code"

    return {
        "request_type": request_type,
        "workflow_phase": "initialization",
        "workflow_status": "active",
        "messages": [AIMessage(content=f"Classified request as: {request_type}")],
    }


def route_next_action(state: ManagerGraphState) -> str:
    """Dynamic routing based on current workflow state."""
    request_type = state.get("request_type", "generate_code")
    workflow_phase = state.get("workflow_phase")

    # Handle status requests
    if request_type == "status":
        return "provide_status"

    # Handle rule updates - treat as error for now
    if request_type == "update_rules":
        return "handle_error"

    # Handle session resumption - treat as error for now
    if request_type == "resume_session":
        return "handle_error"

    # Main workflow routing for code generation
    if request_type == "generate_code":
        # Check for help requests first (highest priority)
        if state.get("needs_help", False):
            return "handle_help_request"

        # Check current state and route accordingly
        if not state.get("plan"):
            return "start_planner"
        elif not state.get("generated_code"):
            return "start_programmer"
        elif not state.get("review_feedback"):
            return "start_reviewer"
        elif state.get("needs_revision", False):
            return "restart_programmer"
        else:
            return "finalize_workflow"

    return "handle_error"


async def start_planner(state: ManagerGraphState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Start planner session."""
    if config is None:
        config = {}
    planner_session = create_planner_session(state)
    print(f"[MANAGER] start_planner: job={state.get('job_id')} session={planner_session.session_id}")

    # Simulate planner execution
    results = simulate_graph_execution(planner_session.session_id, "planner")

    if "error" in results:
        return {
            "error": results["error"],
            "messages": [AIMessage(content=f"Failed to start planner: {results['error']}")],
        }

    return {
        "planner_session": planner_session,
        "workflow_phase": "planning",
        "plan": results.get("plan"),
        "plan_approved": results.get("plan_approved", False),
        "messages": [AIMessage(content=f"Planner session {planner_session.session_id} completed plan creation")],
    }


async def start_programmer(state: ManagerGraphState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Start programmer session with current plan."""
    if config is None:
        config = {}
    if not state.get("plan"):
        return {
            "error": "Cannot start programmer without plan",
            "messages": [AIMessage(content="Error: No plan available for programmer")],
        }

    programmer_session = create_programmer_session(state)
    print(f"[MANAGER] start_programmer: job={state.get('job_id')} session={programmer_session.session_id} plan_present={bool(state.get('plan'))}")

    # Simulate programmer execution
    results = simulate_graph_execution(programmer_session.session_id, "programmer")

    if "error" in results:
        return {
            "error": results["error"],
            "messages": [AIMessage(content=f"Failed to start programmer: {results['error']}")],
        }

    return {
        "programmer_session": programmer_session,
        "workflow_phase": "programming",
        "generated_code": results.get("generated_code"),
        "messages": [AIMessage(content=f"Programmer session {programmer_session.session_id} completed code generation")],
    }


async def restart_programmer(state: ManagerGraphState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Restart programmer with reviewer feedback."""
    if config is None:
        config = {}
    review_feedback = state.get("review_feedback")
    if not review_feedback:
        return {
            "error": "Cannot restart programmer without review feedback",
            "messages": [AIMessage(content="Error: No review feedback for programmer revision")],
        }

    # Create revision context in state
    revision_notes = [
        f"REVISION REQUIRED: Addressing {len(review_feedback.issues)} reviewer issues:",
        *[f"- {issue}" for issue in review_feedback.issues]
    ]

    if review_feedback.suggestions:
        revision_notes.extend([
            "Optional improvements:",
            *[f"- {suggestion}" for suggestion in review_feedback.suggestions]
        ])

    # Update state with revision context
    revised_state = {**state, "context_notes": state.get("context_notes", []) + revision_notes}
    programmer_session = create_programmer_session(revised_state)
    print(f"[MANAGER] restart_programmer: job={state.get('job_id')} session={programmer_session.session_id} issues={len(review_feedback.issues) if review_feedback else 0}")

    # Simulate programmer revision
    results = simulate_graph_execution(programmer_session.session_id, "programmer")

    if "error" in results:
        return {
            "error": results["error"],
            "messages": [AIMessage(content=f"Failed to restart programmer: {results['error']}")],
        }

    return {
        "programmer_session": programmer_session,
        "workflow_phase": "programming",
        "needs_revision": False,  # Clear the flag
        "generated_code": results.get("generated_code"),
        "context_notes": revised_state["context_notes"],
        "messages": [AIMessage(content=f"Programmer session {programmer_session.session_id} completed revision")],
    }


async def start_reviewer(state: ManagerGraphState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Start reviewer session with generated code."""
    if config is None:
        config = {}
    if not state.get("generated_code"):
        return {
            "error": "Cannot start reviewer without generated code",
            "messages": [AIMessage(content="Error: No generated code available for review")],
        }

    reviewer_session = create_reviewer_session(state)
    print(f"[MANAGER] start_reviewer: job={state.get('job_id')} session={reviewer_session.session_id} code_present={bool(state.get('generated_code'))}")

    # Simulate reviewer execution
    results = simulate_graph_execution(reviewer_session.session_id, "reviewer")

    if "error" in results:
        return {
            "error": results["error"],
            "messages": [AIMessage(content=f"Failed to start reviewer: {results['error']}")],
        }

    # Set needs_revision flag based on review results
    review_feedback = results.get("review_feedback")
    needs_revision = review_feedback and not review_feedback.approved

    return {
        "reviewer_session": reviewer_session,
        "workflow_phase": "reviewing",
        "review_feedback": review_feedback,
        "needs_revision": needs_revision,
        "messages": [AIMessage(content=f"Reviewer session {reviewer_session.session_id} completed code review")],
    }


async def provide_status(state: ManagerGraphState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Provide current workflow status."""
    if config is None:
        config = {}
    workflow_phase = state.get("workflow_phase", "unknown")
    job_id = state.get("job_id", "unknown")

    # Build status report
    status_parts = [f"**Job ID:** {job_id}", f"**Current Phase:** {workflow_phase}"]

    # Session information
    if state.get("planner_session"):
        status_parts.append(f"**Planner:** {state['planner_session']['status']}")
    if state.get("programmer_session"):
        status_parts.append(f"**Programmer:** {state['programmer_session']['status']}")
    if state.get("reviewer_session"):
        status_parts.append(f"**Reviewer:** {state['reviewer_session']['status']}")

    # Progress indicators
    progress_items = []
    if state.get("plan"):
        completed_steps = sum(1 for step in state["plan"].steps if step.completed)
        total_steps = len(state["plan"].steps)
        progress_items.append(f"Plan: {completed_steps}/{total_steps} steps completed")

    if state.get("generated_code"):
        progress_items.append(f"Code: Generated {state['generated_code']['class_name']}")

    if state.get("review_feedback"):
        review_status = "✅ Approved" if state["review_feedback"].approved else "❌ Needs Revision"
        progress_items.append(f"Review: {review_status}")

    if progress_items:
        status_parts.extend(["**Progress:**", *[f"- {item}" for item in progress_items]])

    status_message = "\n".join(status_parts)
    print(f"[MANAGER] provide_status: job={job_id} phase={workflow_phase} summary={status_message[:120]}")

    return {
        "messages": [AIMessage(content=status_message)],
    }


async def finalize_workflow(state: ManagerGraphState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Finalize the workflow and provide final results."""
    if config is None:
        config = {}
    generated_code = state.get("generated_code")
    review_feedback = state.get("review_feedback")

    if not generated_code:
        return {
            "error": "Cannot finalize without generated code",
            "messages": [AIMessage(content="Error: No code was generated")],
        }

    approval_status = "approved" if review_feedback and review_feedback.approved else "pending review"

    final_message = f"""
## Code Generation Complete ✅

**Generated Class:** {generated_code.class_name}
**Methods:** {len(generated_code.methods)}
**Lines of Code:** {len(generated_code.code.split(chr(10)))}
**Status:** {approval_status}

**Next Steps:**
1. Save the generated code to a .cs file
2. Add to your Siemens NX project
3. Compile and test with sample CAD models

The code is ready for use in Siemens NX Open API validation workflows.
"""

    return {
        "workflow_phase": "completed",
        "workflow_status": "completed",
        "messages": [AIMessage(content=final_message)],
    }


async def handle_help_request(state: ManagerGraphState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Handle requests for help from agents."""
    if config is None:
        config = {}
    help_request = state.get("help_request", "Agent requested assistance")

    return {
        "workflow_status": "needs_assistance",
        "needs_help": False,  # Clear the flag
        "messages": [AIMessage(content=f"Help requested: {help_request}. Human intervention may be needed.")],
    }


async def handle_error(state: ManagerGraphState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Handle routing errors and unknown states."""
    if config is None:
        config = {}
    error_msg = state.get("error", "Unknown routing error occurred")

    return {
        "workflow_status": "error",
        "messages": [AIMessage(content=f"Workflow error: {error_msg}. Please restart or contact support.")],
    }
