"""Programmer graph nodes with agentic behavior."""

from typing import Any
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI
from packages.shared.src.types import ProgrammerGraphState, GeneratedCode, PlanStep
from datetime import datetime
import re

# Import tools
from tools import (
    validate_code,
    update_plan,
    request_help,
    mark_step_completed,
    search_nx_docs,
)


PROGRAMMER_SYSTEM_PROMPT = """You are an expert C# and Siemens NX Open API programmer with access to tools.

Your task is to generate complete, production-ready C# code that validates CAD models using NX Open API.

You have access to these tools:
- validate_code: Check C# code for syntax errors and NX Open best practices
- search_nx_docs: Search NX Open documentation for APIs and examples
- mark_step_completed: Mark a plan step as completed
- update_plan: Request changes to the plan if needed
- request_help: Ask for human help when stuck

IMPORTANT WORKFLOW:
1. Review the plan and understand what needs to be done
2. Search documentation if unsure about NX Open APIs
3. Generate the C# code
4. Use validate_code to check for errors BEFORE finalizing
5. If validation fails, fix the issues and validate again
6. Mark steps as completed as you progress
7. If stuck after multiple attempts, use request_help

Generate complete C# code with:
- Proper namespace and using statements
- NX Open session management
- Validation logic for each rule
- Comprehensive error handling
- Clear validation reports

Work methodically through the plan steps."""


async def generate_action(state: ProgrammerGraphState, config: dict[str, Any]) -> dict[str, Any]:
    """
    Generate code or take action using tools.

    This node uses an LLM with tools to autonomously:
    - Generate code
    - Validate code
    - Search documentation
    - Mark steps complete
    - Request plan updates
    - Ask for help
    """
    plan = state.get("plan")
    rules = state.get("rules", [])
    iteration = state.get("iteration", 0)
    context_notes = state.get("context_notes", [])
    generated_code = state.get("generated_code")

    if not plan:
        return {
            "error": "No plan provided",
            "messages": [AIMessage(content="Error: No plan available for code generation")],
        }

    # Prepare context
    rules_text = "\n".join([f"{i+1}. {rule.content}" for i, rule in enumerate(rules)])

    # Format plan steps with completion status
    plan_steps_text = []
    for i, step in enumerate(plan.steps):
        status = "✓" if step.completed else "○"
        plan_steps_text.append(f"{status} Step {i+1}: {step.description}")
        if step.outcome:
            plan_steps_text.append(f"  Outcome: {step.outcome}")

    plan_text = f"""
Strategy: {plan.strategy}

Steps:
{chr(10).join(plan_steps_text)}

NX Open APIs: {', '.join(plan.nx_open_apis)}

Validation Approach: {plan.validation_approach}
"""

    # Context from previous attempts
    context_summary = "\n".join(context_notes[-3:]) if context_notes else "First attempt"

    # Bind tools to LLM
    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    tools = [validate_code, search_nx_docs, mark_step_completed, update_plan, request_help]
    llm_with_tools = llm.bind_tools(tools)

    # Build messages
    messages = state.get("messages", [])

    # Add system prompt if this is first message or after diagnosis
    if not messages or any("diagnosed" in msg.content.lower() for msg in messages[-2:] if hasattr(msg, 'content')):
        messages.append(SystemMessage(content=PROGRAMMER_SYSTEM_PROMPT))

    # Add current context
    if iteration == 0:
        prompt = f"""Generate complete C# NX Open validation code based on:

VALIDATION RULES:
{rules_text}

CODE GENERATION PLAN:
{plan_text}

Use your tools to:
1. Search docs if needed for NX Open APIs
2. Generate the complete C# code
3. Validate the code with validate_code tool
4. Mark steps as completed
5. Request help if stuck

Start by generating the code."""
    else:
        prompt = f"""Continue working on the C# NX Open validation code.

Iteration: {iteration}
Previous context: {context_summary}

Current plan status:
{plan_text}

{'Current code class: ' + generated_code.class_name if generated_code else 'No code generated yet'}

{'Validation errors need fixing: ' + str(state.get('validation_errors', [])) if state.get('validation_errors') else ''}

Use your tools to make progress. If you've fixed issues, validate again."""

    messages.append(HumanMessage(content=prompt))

    # Let the agent decide what to do
    response = await llm_with_tools.ainvoke(messages)
    messages.append(response)

    # Execute any tool calls
    if response.tool_calls:
        for tool_call in response.tool_calls:
            # Execute the tool
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]

            # Find and execute the tool
            tool_func = next((t for t in tools if t.name == tool_name), None)
            if tool_func:
                tool_result = tool_func.invoke(tool_args)
                messages.append(
                    ToolMessage(
                        content=str(tool_result),
                        tool_call_id=tool_call["id"],
                        name=tool_name,
                    )
                )

    return {
        "messages": messages,
        "iteration": iteration + 1,
    }


async def extract_code(state: ProgrammerGraphState, config: dict[str, Any]) -> dict[str, Any]:
    """Extract and parse the generated C# code from messages."""
    messages = state.get("messages", [])

    # Look for code in recent AI messages
    code = None
    for msg in reversed(messages):
        if isinstance(msg, AIMessage) and hasattr(msg, "content"):
            content = msg.content

            # Try to extract code
            if "```csharp" in content:
                code = content.split("```csharp")[1].split("```")[0].strip()
                break
            elif "```c#" in content:
                code = content.split("```c#")[1].split("```")[0].strip()
                break
            elif "```" in content and "class" in content:
                code = content.split("```")[1].split("```")[0].strip()
                break

    if not code:
        return {
            "error": "Failed to extract code from agent messages",
            "validation_errors": ["No valid C# code found in generated output"],
        }

    # Extract metadata
    class_match = re.search(r"class\s+(\w+)", code)
    class_name = class_match.group(1) if class_match else "NXValidator"

    method_matches = re.findall(r"(?:public|private|protected)\s+\w+\s+(\w+)\s*\(", code)
    methods = list(set(method_matches))

    namespace_matches = re.findall(r"using\s+([\w.]+);", code)
    dependencies = list(set(namespace_matches))

    generated_code = GeneratedCode(
        code=code, class_name=class_name, methods=methods, dependencies=dependencies
    )

    # Record in iteration history
    from shared.types import IterationRecord
    iteration_history = state.get("iteration_history", [])
    iteration_history.append(
        IterationRecord(
            iteration_number=state.get("iteration", 0),
            action="extract_code",
            result=f"Extracted {class_name} with {len(methods)} methods",
            timestamp=datetime.now().isoformat(),
        )
    )

    return {
        "generated_code": generated_code,
        "iteration_history": iteration_history,
        "messages": [
            AIMessage(
                content=f"Extracted C# code: {class_name} with {len(methods)} methods, {len(code.split(chr(10)))} lines"
            )
        ],
    }


async def check_iteration_limit(
    state: ProgrammerGraphState, config: dict[str, Any]
) -> dict[str, Any]:
    """Check if maximum iterations reached."""
    iteration = state.get("iteration", 0)
    max_iterations = state.get("max_iterations", 5)

    if iteration >= max_iterations:
        return {
            "error": f"Maximum iterations ({max_iterations}) reached",
            "messages": [
                AIMessage(
                    content=f"Reached maximum iterations ({max_iterations}), proceeding with current code"
                )
            ],
        }

    return {}


async def handle_tool_response(
    state: ProgrammerGraphState, config: dict[str, Any]
) -> dict[str, Any]:
    """Process the results of tool calls and update state accordingly."""
    messages = state.get("messages", [])

    # Check if any tool was called
    last_tool_messages = [msg for msg in messages[-5:] if isinstance(msg, ToolMessage)]

    if not last_tool_messages:
        return {}

    # Check for specific tool results
    updates = {}

    for tool_msg in last_tool_messages:
        tool_name = tool_msg.name
        content = tool_msg.content

        if tool_name == "request_help":
            updates["needs_help"] = True
            updates["help_request"] = content

        elif tool_name == "update_plan":
            updates["plan_change_request"] = content

        elif tool_name == "validate_code" and "failed" in content.lower():
            # Extract validation errors
            errors = []
            for line in content.split("\n"):
                if line.strip().startswith("- "):
                    errors.append(line.strip()[2:])
            updates["validation_errors"] = errors

        elif tool_name == "mark_step_completed":
            # Update plan steps - in real implementation would parse and update
            updates["context_notes"] = state.get("context_notes", []) + [f"Step completed: {content[:100]}"]

    return updates
