"""Shared error diagnosis node for analyzing and recovering from errors."""

from typing import Any
from langchain_core.messages import AIMessage, SystemMessage, HumanMessage
from langchain_openai import ChatOpenAI
from datetime import datetime


DIAGNOSIS_SYSTEM_PROMPT = """You are an expert debugger and problem solver for C# NX Open API code generation.

Your task is to analyze errors and provide actionable guidance on how to fix them.

When analyzing an error:
1. Identify the root cause
2. Explain what went wrong
3. Provide specific, concrete steps to fix it
4. Suggest what to do differently

Focus on:
- Syntax errors: mismatched braces, missing semicolons, typos
- NX Open API usage: incorrect methods, missing namespaces, wrong parameters
- Logic errors: incorrect validation approach, missing steps
- Best practices: error handling, resource management

Be concise and actionable."""


async def diagnose_error(state: dict[str, Any], config: dict[str, Any] = None) -> dict[str, Any]:
    """
    Analyze an error and provide diagnosis with recovery steps.

    Args:
        state: Current graph state with error information
        config: Runtime configuration

    Returns:
        dict: Updated state with diagnosis and recovery plan
    """
    if config is None:
        config = {}
    error = state.get("error")
    validation_errors = state.get("validation_errors", [])
    generated_code = state.get("generated_code")
    plan = state.get("plan")
    iteration = state.get("iteration", 0)

    if not error and not validation_errors:
        return {
            "error": None,
            "context_notes": state.get("context_notes", []) + ["No error to diagnose"],
        }

    # Prepare context for diagnosis
    error_context = []
    if error:
        error_context.append(f"Error: {error}")
    if validation_errors:
        error_context.append(f"Validation errors: {', '.join(validation_errors)}")
    if generated_code:
        error_context.append(f"Generated code class: {generated_code.class_name}")
    if plan:
        error_context.append(f"Plan strategy: {plan.strategy}")

    error_summary = "\n".join(error_context)

    # Use LLM to diagnose
    llm = ChatOpenAI(model="gpt-5")  # GPT-5 only supports default temperature (1)

    messages = [
        SystemMessage(content=DIAGNOSIS_SYSTEM_PROMPT),
        HumanMessage(
            content=f"""Analyze this error and provide a diagnosis with recovery steps:

{error_summary}

Iteration: {iteration}

Previous context notes:
{chr(10).join(state.get('context_notes', [])[-3:])}

Provide:
1. Root cause analysis
2. Specific steps to fix the issue
3. What to do differently this time"""
        ),
    ]

    response = await llm.ainvoke(messages)
    diagnosis = response.content

    # Record this diagnosis
    iteration_history = state.get("iteration_history", [])
    from packages.shared.src.types import IterationRecord

    iteration_history.append(
        IterationRecord(
            iteration_number=iteration,
            action="diagnose_error",
            result=diagnosis[:200],  # Truncate for brevity
            timestamp=datetime.now().isoformat(),
        )
    )

    # Increment iteration so diagnosis counts as progress and avoids
    # re-entering the same error loop indefinitely.
    return {
        "error": None,  # Clear the error after diagnosis
        "validation_errors": [],  # Clear validation errors
        "context_notes": state.get("context_notes", [])
        + [f"Diagnosis (iteration {iteration}): {diagnosis}"],
        "iteration_history": iteration_history,
        "messages": [AIMessage(content=f"Error diagnosed:\n{diagnosis}")],
        "iteration": iteration + 1,
    }
