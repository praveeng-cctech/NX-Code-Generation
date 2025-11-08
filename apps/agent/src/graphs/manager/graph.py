"""Enhanced Manager graph with dynamic routing."""

from langgraph.graph import StateGraph, END, START
from packages.shared.src.types import ManagerGraphState
from .nodes import (
    initialize_request,
    classify_request,
    route_next_action,
    start_planner,
    start_programmer,
    restart_programmer,
    start_reviewer,
    provide_status,
    finalize_workflow,
    handle_help_request,
    handle_error,
)


# Create the enhanced manager workflow with dynamic routing
workflow = StateGraph(ManagerGraphState)

# Add all nodes
workflow.add_node("initialize_request", initialize_request)
workflow.add_node("classify_request", classify_request)
workflow.add_node("start_planner", start_planner)
workflow.add_node("start_programmer", start_programmer)
workflow.add_node("restart_programmer", restart_programmer)
workflow.add_node("start_reviewer", start_reviewer)
workflow.add_node("provide_status", provide_status)
workflow.add_node("finalize_workflow", finalize_workflow)
workflow.add_node("handle_help_request", handle_help_request)
workflow.add_node("handle_error", handle_error)

# Add entry point
workflow.add_edge(START, "initialize_request")
workflow.add_edge("initialize_request", "classify_request")

# Add dynamic routing from classify_request
workflow.add_conditional_edges(
    "classify_request",
    route_next_action,
    {
        "start_planner": "start_planner",
        "start_programmer": "start_programmer",
        "restart_programmer": "restart_programmer",
        "start_reviewer": "start_reviewer",
        "provide_status": "provide_status",
        "finalize_workflow": "finalize_workflow",
        "handle_help_request": "handle_help_request",
        "handle_error": "handle_error",
    }
)

# Each action node can route back to dynamic routing
for node_name in ["start_planner", "start_programmer", "restart_programmer", "start_reviewer"]:
    workflow.add_conditional_edges(
        node_name,
        route_next_action,
        {
            "start_planner": "start_planner",
            "start_programmer": "start_programmer",
            "restart_programmer": "restart_programmer",
            "start_reviewer": "start_reviewer",
            "provide_status": "provide_status",
            "finalize_workflow": "finalize_workflow",
            "handle_help_request": "handle_help_request",
            "handle_error": "handle_error",
        }
    )

# Terminal nodes
workflow.add_edge("provide_status", END)
workflow.add_edge("finalize_workflow", END)
workflow.add_edge("handle_help_request", END)
workflow.add_edge("handle_error", END)

# Compile the graph
graph = workflow.compile()
graph.name = "NX Code Generator - Enhanced Manager"
