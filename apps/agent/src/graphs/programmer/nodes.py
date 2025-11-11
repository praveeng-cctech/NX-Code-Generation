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


PROGRAMMER_SYSTEM_PROMPT = """You are an expert C# and Siemens NX Open API programmer.

Your task is to generate complete, production-ready C# code that validates CAD models using NX Open API.

IMPORTANT: Your PRIMARY task is to write the C# code. Generate it directly in ```csharp blocks.

You have optional tools available:
- validate_code: Check C# code for syntax errors and NX Open best practices
- search_nx_docs: Search NX Open documentation for APIs and examples
- mark_step_completed: Mark a plan step as completed
- update_plan: Request changes to the plan if needed
- request_help: Ask for human help when stuck

WORKFLOW:
1. Read the validation rules and plan
2. Generate the complete C# code immediately (wrap in ```csharp blocks)
3. Only use tools if you need additional information

Generate complete C# code with:
- Proper namespace and using statements
- NX Open session management
- Validation logic for each rule
- Comprehensive error handling
- Clear validation reports

Focus on writing code, not using tools."""


async def generate_action(state: ProgrammerGraphState, config: dict[str, Any] = None) -> dict[str, Any]:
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
    if config is None:
        config = {}
    plan = state.get("plan")
    rules = state.get("rules", [])
    iteration = state.get("iteration", 0)
    context_notes = state.get("context_notes", [])
    generated_code = state.get("generated_code")
    needs_revision = state.get("needs_revision", False)

    # Entry debug log
    try:
        job = state.get("job_id", "-")
        rules_count = len(rules)
        plan_strategy = getattr(plan, "strategy", None) if plan else None
        print(f"[PROGRAMMER] generate_action ENTRY: job={job} iter={iteration} rules={rules_count} plan={plan_strategy}")
        
        # Log to file
        from utils.iteration_logger import get_logger
        logger = get_logger()
        logger.log_code_generation(
            iteration=iteration,
            plan=plan_strategy or "No plan",
            context_notes=context_notes,
            response="Starting code generation..."
        )
    except Exception as e:
        print(f"[PROGRAMMER] Logging failed: {e}")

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
    
    # CRITICAL FIX: Clean up incomplete tool calls when starting a new revision
    # OpenAI requires tool_calls to be immediately followed by ToolMessages
    # When we come back from Reviewer, we need to filter out orphaned tool_calls
    if needs_revision or iteration > 0:
        cleaned_messages = []
        i = 0
        while i < len(messages):
            msg = messages[i]
            # If this is an AI message with tool_calls
            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                # Check if the next messages are ToolMessages responding to these calls
                expected_tool_call_ids = {tc['id'] for tc in msg.tool_calls}
                j = i + 1
                found_tool_responses = set()
                
                # Look ahead for ToolMessages
                while j < len(messages) and isinstance(messages[j], ToolMessage):
                    found_tool_responses.add(messages[j].tool_call_id)
                    j += 1
                
                # If all tool calls have responses, keep the AI message and the ToolMessages
                if expected_tool_call_ids.issubset(found_tool_responses):
                    cleaned_messages.append(msg)
                    # Add the ToolMessages
                    for k in range(i + 1, j):
                        cleaned_messages.append(messages[k])
                    i = j
                else:
                    # Orphaned tool_calls - strip them out, keep just the text content
                    if msg.content:
                        cleaned_messages.append(AIMessage(content=msg.content))
                    i += 1
            else:
                # Regular message, keep it
                cleaned_messages.append(msg)
                i += 1
        
        messages = cleaned_messages
        print(f"[PROGRAMMER] Cleaned messages: {len(state.get('messages', []))} -> {len(messages)}")

    # Add system prompt if this is first message or after diagnosis
    if not messages or any("diagnosed" in msg.content.lower() for msg in messages[-2:] if hasattr(msg, 'content')):
        messages.append(SystemMessage(content=PROGRAMMER_SYSTEM_PROMPT))

    # Check how many tool messages we've had
    recent_tool_calls = sum(1 for msg in messages[-10:] if hasattr(msg, 'tool_calls') and msg.tool_calls)

    # Add current context
    if iteration == 0:
        prompt = f"""Generate complete C# NX Open validation code based on:

VALIDATION RULES:
{rules_text}

CODE GENERATION PLAN:
{plan_text}

IMPORTANT: Generate the complete C# code now. Wrap it in ```csharp code blocks.
You can search docs if needed, but your main task is to write the C# code."""
    elif recent_tool_calls > 3:
        # We've used tools enough, time to actually generate code
        prompt = f"""You've used tools {recent_tool_calls} times. Now generate the actual C# code.

VALIDATION RULES:
{rules_text}

PLAN:
{plan_text}

{f'''PREVIOUS CODE (improve/fix this):
```csharp
{generated_code.code}
```
''' if generated_code else ''}

IMPORTANT: Write the complete C# NX Open validation code now in ```csharp blocks.
Stop using tools and generate the code."""
    else:
        # Build context from recent tool outputs
        recent_tool_outputs = []
        for msg in reversed(messages[-10:]):
            if isinstance(msg, ToolMessage):
                recent_tool_outputs.append(f"- {msg.name}: {msg.content[:200]}...")
        tool_context = "\n".join(recent_tool_outputs[-3:]) if recent_tool_outputs else "No recent tool outputs"
        
        prompt = f"""Continue working on the C# NX Open validation code.

Iteration: {iteration}
Previous context: {context_summary}

Current plan status:
{plan_text}

{f'''CURRENT CODE (needs improvement):
```csharp
{generated_code.code}
```
''' if generated_code else 'No code generated yet'}

{f'''VALIDATION ERRORS TO FIX:
{chr(10).join("- " + str(err) for err in state.get('validation_errors', []))}
''' if state.get('validation_errors') else ''}

RECENT TOOL OUTPUTS:
{tool_context}

TASK: Fix the issues and generate the improved C# code. Wrap code in ```csharp blocks."""

    messages.append(HumanMessage(content=prompt))

    # Let the agent decide what to do
    response = await llm_with_tools.ainvoke(messages)

    # Normalize response into an AIMessage-like object so downstream
    # code (extract_code) can reliably inspect .content and any tool_calls.
    if hasattr(response, "content"):
        ai_resp = response
    else:
        # Fallback: wrap into AIMessage
        ai_resp = AIMessage(content=getattr(response, "text", str(response)))

    # Debug: show assistant response preview
    preview = getattr(ai_resp, 'content', '')[:200] if hasattr(ai_resp, 'content') else str(ai_resp)[:200]
    print(f"[PROGRAMMER] Assistant response preview: {preview}")
    
    # Log response to file
    try:
        from utils.iteration_logger import get_logger
        logger = get_logger()
        full_response = getattr(ai_resp, 'content', str(ai_resp))
        logger.log_code_generation(
            iteration=iteration,
            plan=getattr(plan, "strategy", "No plan") if plan else "No plan",
            context_notes=context_notes,
            response=full_response
        )
    except Exception as e:
        print(f"[PROGRAMMER] Response logging failed: {e}")

    messages.append(ai_resp)

    # Debug: log a short preview of the assistant response to help troubleshooting
    try:
        preview = ai_resp.content[:400].replace('\n', ' ')
        print(f"[PROGRAMMER] Assistant response preview: {preview}")
    except Exception:
        pass

    # Don't execute tools here - let handle_tool_response do it
    # Just return the response with tool_calls attached
    return {
        "messages": messages,
    }


async def extract_code(state: ProgrammerGraphState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Extract C# code from agent messages."""
    if config is None:
        config = {}

    messages = state.get("messages", [])
    iteration = state.get("iteration", 0)
    print(f"[PROGRAMMER] extract_code ENTRY: iter={iteration} messages={len(messages)}")

    # Look for code in the most recent messages
    code = None
    for message in reversed(messages[-5:]):  # Check last 5 messages
        content = getattr(message, "content", str(message))
        
        # Look for C# code blocks
        if "```csharp" in content:
            code = content.split("```csharp")[1].split("```")[0].strip()
            break
        elif "```c#" in content:
            code = content.split("```c#")[1].split("```")[0].strip()
            break
        # Sometimes code is provided without markers
        elif "class " in content and "using " in content:
            code = content.strip()
            break

    if not code:
        print(f"[PROGRAMMER] extract_code FAILED: no code found in messages preview")
        
        # Log failure to file
        try:
            from utils.iteration_logger import get_logger
            logger = get_logger()
            logger.log_code_extraction(iteration=iteration, code_obj=None, success=False)
        except Exception:
            pass
        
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

    # Log successful extraction
    try:
        from utils.iteration_logger import get_logger
        logger = get_logger()
        logger.log_code_extraction(iteration=iteration, code_obj=generated_code, success=True)
    except Exception:
        pass

    # Save code version to file
    try:
        import os
        job_id = state.get("job_id", "unknown")
        output_dir = os.path.join("output", "code_versions", job_id)
        os.makedirs(output_dir, exist_ok=True)
        
        version_file = os.path.join(output_dir, f"iteration_{iteration:02d}_{class_name}.cs")
        with open(version_file, "w", encoding="utf-8") as f:
            f.write(code)
        print(f"[PROGRAMMER] Saved code version to {version_file}")
    except Exception as e:
        print(f"[PROGRAMMER] Failed to save code version: {e}")

    # Record in iteration history
    from packages.shared.src.types import IterationRecord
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
    state: ProgrammerGraphState, config: dict[str, Any] = None
    ) -> dict[str, Any]:
        """Check if maximum iterations reached."""
        if config is None:
            config = {}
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

        # If we haven't hit the limit, increment the iteration counter so
        # repeated generate->extract->check cycles make forward progress.
        # Without this, the graph can loop indefinitely because iteration
        # never changes when no tools are invoked.
        return {"iteration": iteration + 1}


async def handle_tool_response(
    state: ProgrammerGraphState, config: dict[str, Any] = None
) -> dict[str, Any]:
    """Execute tool calls and process results."""
    if config is None:
        config = {}

    messages = state.get("messages", [])

    # Get the last AI message with tool calls
    last_message = messages[-1] if messages else None
    if not last_message or not hasattr(last_message, "tool_calls") or not last_message.tool_calls:
        return {}

    # Log tool call detection
    print(f"[PROGRAMMER] handle_tool_response: {len(last_message.tool_calls)} tool call(s) detected")

    # Import tools
    tools = [validate_code, search_nx_docs, mark_step_completed, update_plan, request_help]

    # Execute each tool call
    new_messages = []
    updates = {}
    iteration = state.get("iteration", 0)

    for tool_call in last_message.tool_calls:
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        
        print(f"[PROGRAMMER] Executing tool: {tool_name} with args: {list(tool_args.keys())}")

        # Find and execute the tool
        tool_func = next((t for t in tools if t.name == tool_name), None)
        if tool_func:
            tool_result = tool_func.invoke(tool_args)
            
            # Log tool call and response to file
            try:
                from utils.iteration_logger import get_logger
                logger = get_logger()
                logger.log_tool_call(
                    iteration=iteration,
                    tool_name=tool_name,
                    tool_args=tool_args,
                    tool_result=str(tool_result)
                )
            except Exception as e:
                print(f"[PROGRAMMER] Tool logging failed: {e}")
            
            new_messages.append(
                ToolMessage(
                    content=str(tool_result),
                    tool_call_id=tool_call["id"],
                    name=tool_name,
                )
            )

            # Process specific tool results
            if tool_name == "request_help":
                updates["needs_help"] = True
                updates["help_request"] = str(tool_result)

            elif tool_name == "update_plan":
                updates["plan_change_request"] = str(tool_result)

            elif tool_name == "validate_code":
                # Check if validation passed or failed
                result_str = str(tool_result)
                if "failed" in result_str.lower() or "error" in result_str.lower():
                    # Extract validation errors
                    errors = []
                    for line in result_str.split("\n"):
                        if line.strip().startswith("- "):
                            errors.append(line.strip()[2:])
                    if errors:
                        updates["validation_errors"] = errors
                else:
                    # Validation passed - clear errors
                    updates["validation_errors"] = []

            elif tool_name == "mark_step_completed":
                updates["context_notes"] = state.get("context_notes", []) + [
                    f"Step completed: {str(tool_result)[:100]}"
                ]

    updates["messages"] = new_messages
    updates["iteration"] = iteration + 1

    return updates


async def request_help_interrupt(state: ProgrammerGraphState, config: Any = None) -> dict[str, Any]:
    """Interrupt workflow and request human help."""
    iteration = state.get("iteration", 0)
    return {
        "error": "Agent requested human help.",
        "messages": [
            AIMessage(content=f"🛑 Agent interrupted at iteration {iteration}. Human help requested.")
        ],
    }
