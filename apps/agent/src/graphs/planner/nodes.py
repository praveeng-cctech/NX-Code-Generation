"""Planner graph nodes."""

from typing import Any
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from packages.shared.src.types import PlannerGraphState, CodeGenerationPlan, PlanStep
import uuid
import json


PLANNER_SYSTEM_PROMPT = """You are an expert in Siemens NX Open API and C# programming.
Your task is to analyze validation rules in natural language and create a detailed plan for generating C# code.

The generated C# code should:
1. Use NX Open API to access CAD model elements
2. Validate the model against the provided rules
3. Generate a report with validation results

Provide your plan in the following JSON format:
{
    "strategy": "Brief description of the overall approach",
    "steps": [
        {"description": "Step 1 description"},
        {"description": "Step 2 description"},
        ...
    ],
    "nx_open_apis": ["List of NX Open classes/methods to use"],
    "validation_approach": "Description of how validation will be performed"
}

Note: Each step should be a dictionary with a "description" field.
"""


async def analyze_rules(state: PlannerGraphState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Analyze validation rules and create a plan."""
    if config is None:
        config = {}
    rules = state.get("rules", [])

    if not rules:
        return {
            "error": "No rules to analyze",
            "messages": [AIMessage(content="Error: No validation rules provided")],
        }

    # Format rules for LLM
    rules_text = "\n".join([f"{i+1}. {rule.content}" for i, rule in enumerate(rules)])

    # Use LLM to create plan
    llm = ChatOpenAI(model="gpt-5")  # GPT-5 only supports default temperature (1)

    messages = [
        SystemMessage(content=PLANNER_SYSTEM_PROMPT),
        HumanMessage(
            content=f"""Please analyze these validation rules and create a detailed plan for generating C# NX Open validation code:

Validation Rules:
{rules_text}

Provide a comprehensive plan in JSON format."""
        ),
    ]

    response = await llm.ainvoke(messages)

    # Parse the plan from response
    try:
        # Extract JSON from response
        content = response.content
        if "```json" in content:
            json_str = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            json_str = content.split("```")[1].split("```")[0].strip()
        else:
            json_str = content.strip()

        plan_dict = json.loads(json_str)

        # Convert steps to PlanStep objects if they're just strings
        if plan_dict.get("steps") and isinstance(plan_dict["steps"][0], str):
            plan_dict["steps"] = [
                {"id": str(uuid.uuid4()), "description": step, "completed": False}
                for step in plan_dict["steps"]
            ]
        elif plan_dict.get("steps") and isinstance(plan_dict["steps"][0], dict):
            # Add IDs if not present
            for step in plan_dict["steps"]:
                if "id" not in step:
                    step["id"] = str(uuid.uuid4())
                if "completed" not in step:
                    step["completed"] = False

        plan = CodeGenerationPlan(**plan_dict)

        return {
            "plan": plan,
            "messages": [
                AIMessage(
                    content=f"Created plan with strategy: {plan.strategy}\nSteps: {len(plan.steps)}"
                )
            ],
        }
    except Exception as e:
        return {
            "error": f"Failed to parse plan: {str(e)}",
            "messages": [AIMessage(content=f"Error parsing plan: {str(e)}\nResponse: {content}")],
        }


async def present_plan(state: PlannerGraphState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Present the plan for review (would interrupt for user approval in full implementation)."""
    if config is None:
        config = {}
    plan = state.get("plan")

    if not plan:
        return {
            "error": "No plan generated",
            "plan_approved": False,
        }

    plan_summary = f"""
## Code Generation Plan

**Strategy:** {plan.strategy}

**Steps:**
{chr(10).join([f"{i+1}. {step.description}" for i, step in enumerate(plan.steps)])}

**NX Open APIs to Use:**
{chr(10).join([f"- {api}" for api in plan.nx_open_apis])}

**Validation Approach:** {plan.validation_approach}
"""

    # In a full implementation, this would interrupt and wait for user approval
    # For now, auto-approve
    return {
        "plan_approved": True,
        "messages": [AIMessage(content=plan_summary)],
    }
