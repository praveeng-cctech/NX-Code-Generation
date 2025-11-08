"""Planner graph definition."""

from langgraph.graph import StateGraph, END, START
from packages.shared.src.types import PlannerGraphState
from .nodes import analyze_rules, present_plan


# Create the planner workflow
workflow = StateGraph(PlannerGraphState)

# Add nodes
workflow.add_node("analyze_rules", analyze_rules)
workflow.add_node("present_plan", present_plan)

# Add edges
workflow.add_edge(START, "analyze_rules")
workflow.add_edge("analyze_rules", "present_plan")
workflow.add_edge("present_plan", END)

# Compile the graph
graph = workflow.compile()
graph.name = "NX Code Generator - Planner"
