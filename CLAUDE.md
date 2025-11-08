# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

NX Code Generator is a Python LangGraph-based tool that generates C# NX Open API validation code from natural language design rules. The system uses a **true agentic multi-agent architecture** with four specialized LangGraph agents (Manager, Planner, Programmer, Reviewer) coordinated by a Supervisor that implements dynamic routing, feedback loops, and autonomous decision-making.

## Commands

### Running the API Server

**Option 1: Using run_server.py (recommended)**
```bash
python run_server.py
```
This script properly configures Python paths and starts the FastAPI server at http://localhost:8000

**Option 2: Using run.py**
```bash
python run.py
```

**Option 3: Direct uvicorn**
```bash
cd apps/api/src
python main.py
```

**Option 4: LangGraph Studio (for debugging/visualizing graphs)**
```bash
langgraph dev
```

### Development Commands

**Install dependencies:**
```bash
poetry install
# or
pip install -r requirements.txt
```

**Run tests:**
```bash
poetry run pytest
# Currently no test directory exists - tests would need to be created
```

**Code formatting:**
```bash
poetry run black .
poetry run ruff check .
```

**Type checking:**
```bash
poetry run mypy .
```

## Architecture

### True Agentic Multi-Agent System

The system implements genuine agentic behavior with:
- **Conditional routing** based on runtime state
- **Feedback loops** between Programmer and Reviewer
- **Tool autonomy** - agents choose which tools to use
- **Self-modification** - agents can update their own plans
- **Error recovery** - diagnosis and retry mechanisms
- **Human-in-the-loop** - agents can request help

### Supervisor Graph (apps/agent/src/graphs/supervisor/)

The **Supervisor** is the top-level coordinator that implements dynamic routing:

```python
Manager → Planner → Programmer ⇄ Reviewer
                        ↓
                  (diagnose_error)
                        ↓
                  (try again with fixes)
```

**Key Features:**
- Uses `add_conditional_edges` for dynamic routing
- State-based decisions via `route_supervisor()` function
- Tracks `stage` to determine which agent to run next
- Implements **Programmer ⇄ Reviewer feedback loop**
- Counts revision iterations to prevent infinite loops

**Flow:**
1. Starts with Manager
2. Routes to Planner
3. Routes to Programmer
4. Routes to Reviewer
5. **If reviewer finds issues:** Routes BACK to Programmer (feedback loop!)
6. **If approved or max reviews reached:** END

### 1. Manager Graph (apps/agent/src/graphs/manager/)

- **Purpose:** Parse validation rules from natural language
- **Routing:** Linear (no conditional edges - simple preprocessing)
- **State:** `ManagerGraphState` with `request_type`, `job_id`, parsed `rules`
- **Output:** List of `ValidationRule` objects

### 2. Planner Graph (apps/agent/src/graphs/planner/)

- **Purpose:** Create structured code generation plan
- **Routing:** Linear (analyzes rules → presents plan)
- **State:** `PlannerGraphState` with `CodeGenerationPlan`
- **Output:** Plan with `PlanStep` objects (id, description, completed, outcome)
- **Note:** Future enhancement: add conditional routing for plan updates

### 3. Programmer Graph (apps/agent/src/graphs/programmer/) **[AGENTIC]**

**This is a true agentic graph with:**

**Conditional Routing:**
- `route_after_generate()` - Routes based on tool calls vs code generation
- `route_after_tool_response()` - Routes to help, extract, or continue
- `route_after_extract()` - Routes to diagnosis or iteration check
- `route_after_iteration_check()` - Routes to END or retry
- `route_after_diagnosis()` - Routes to retry, help, or END

**Feedback Loops:**
```
generate_action → handle_tool_response → generate_action (loop!)
generate_action → extract_code → diagnose_error → generate_action (loop!)
check_iteration_limit → generate_action (loop!)
```

**Tool Autonomy:**
The `generate_action` node gives the LLM access to tools:
- `validate_code` - Check C# syntax and NX Open best practices
- `search_nx_docs` - Search documentation for APIs
- `mark_step_completed` - Track plan progress
- `update_plan` - Request plan modifications
- `request_help` - Ask for human assistance

The LLM autonomously decides which tools to use via `llm.bind_tools(tools)` with `tool_choice: "auto"`.

**Nodes:**
- `generate_action` - LLM with tools generates/fixes code
- `handle_tool_response` - Process tool results, update state
- `extract_code` - Parse C# code from messages
- `check_iteration_limit` - Enforce max iterations
- `diagnose_error` - LLM analyzes errors and suggests fixes
- `request_help_interrupt` - Human help mechanism

**State:** `ProgrammerGraphState` with:
- `iteration` - Current attempt number
- `validation_errors` - Syntax/semantic errors found
- `needs_help` - Whether agent requested assistance
- `context_notes` - Agent's observations

### 4. Reviewer Graph (apps/agent/src/graphs/reviewer/) **[AGENTIC]**

**Conditional Routing:**
- `route_after_review()` - Routes to revision request OR finalize
- Routes BACK to Programmer if issues found (via supervisor)

**Feedback Loop with Programmer:**
```
review_code → prepare_revision_request → [Supervisor routes to Programmer]
```

**Nodes:**
- `review_code` - LLM reviews generated C# code
- `prepare_revision_request` - Formats feedback for programmer
- `finalize_code` - Approves or rejects final code

**State:** `ReviewerGraphState` with:
- `review_feedback` - Issues and suggestions
- `approved` - Whether code passes review
- `needs_revision` - Whether to loop back to programmer
- `review_count` - Track review iterations

### Graph Execution Flow

The agentic workflow:

```
[Supervisor START]
   ↓
[run_manager] → Parse rules
   ↓
[run_planner] → Create plan
   ↓
[run_programmer] → Generate code with tools
   ↓ (uses validate_code tool)
   ↓ (searches docs if needed)
   ↓ (diagnoses errors if validation fails)
   ↓ (retries with fixes)
   ↓
[run_reviewer] → Review generated code
   ↓
   ├─ APPROVED → END
   ├─ NEEDS REVISION → [run_programmer] (FEEDBACK LOOP!)
   └─ MAX REVIEWS → END
```

### State Management

**Base `GraphState`:**
- `messages` - LangChain message history (using `add_messages` reducer)
- `rules_text` - Original natural language rules
- `rules` - Parsed `ValidationRule` objects
- `error` - Optional error message
- `context_notes` - Agent observations and reasoning (NEW!)
- `iteration_history` - Track all attempts with `IterationRecord` (NEW!)

**Specialized States:**
- `ManagerGraphState` - Adds `request_type`, `job_id`
- `PlannerGraphState` - Adds `plan`, `plan_change_request`
- `ProgrammerGraphState` - Adds `generated_code`, `iteration`, `needs_help`, `validation_errors`
- `ReviewerGraphState` - Adds `review_feedback`, `approved`, `review_count`, `needs_revision`
- `SupervisorState` - Adds `stage`, `programmer_revision_count`

**Key Type Definitions** (packages/shared/src/types.py):
- `ValidationRule` - Parsed rule with id, content, category
- `PlanStep` - Individual step with id, description, completed, outcome (NEW!)
- `CodeGenerationPlan` - Strategy, steps (list of `PlanStep`), APIs, approach
- `GeneratedCode` - C# code, class name, methods, dependencies
- `ReviewFeedback` - Approval status, issues, suggestions
- `IterationRecord` - Tracks iteration number, action, result, timestamp (NEW!)

## Project Structure

```
nx-code-generator/
├── apps/
│   ├── agent/src/
│   │   ├── graphs/
│   │   │   ├── manager/          # Linear: parse rules
│   │   │   ├── planner/          # Linear: create plan
│   │   │   ├── programmer/       # AGENTIC: conditional edges, tools, feedback loops
│   │   │   ├── reviewer/         # AGENTIC: conditional routing back to programmer
│   │   │   ├── supervisor/       # AGENTIC: coordinates all agents
│   │   │   └── shared/           # diagnose_error node
│   │   ├── tools/                # LangChain tools for agent autonomy
│   │   │   ├── validate_code_tool.py
│   │   │   ├── search_nx_docs_tool.py
│   │   │   ├── update_plan_tool.py
│   │   │   ├── request_help_tool.py
│   │   │   └── mark_complete_tool.py
│   │   └── utils/                # nx_open_reference.py
│   ├── api/src/                  # FastAPI REST API
│   │   └── main.py               # Uses supervisor graph
│   └── ui/                       # Web UI
├── packages/shared/src/
│   └── types.py                  # Enhanced with PlanStep, IterationRecord
└── langgraph.json                # LangGraph configuration
```

## Important Implementation Details

### Agentic Patterns Implemented

**1. Conditional Routing**
```python
workflow.add_conditional_edges(
    "generate_action",
    route_after_generate,  # Router function examines state
    {
        "handle_tool_response": "handle_tool_response",
        "extract_code": "extract_code",
        "diagnose_error": "diagnose_error",
    },
)
```

**2. Tool Autonomy**
```python
# Programmer node binds tools to LLM
llm_with_tools = llm.bind_tools([
    validate_code,
    search_nx_docs,
    mark_step_completed,
    update_plan,
    request_help
])

# LLM decides which tools to use
response = await llm_with_tools.ainvoke(messages)
```

**3. Feedback Loops**
```python
# Programmer can loop back to itself
workflow.add_conditional_edges(
    "check_iteration_limit",
    route_after_iteration_check,
    {
        "END": END,
        "generate_action": "generate_action",  # LOOP!
    },
)

# Reviewer can send code back to Programmer (via Supervisor)
def route_supervisor(state):
    if state["stage"] == "reviewer" and state["needs_revision"]:
        return "run_programmer"  # FEEDBACK LOOP!
```

**4. Error Recovery**
```python
# diagnose_error node uses LLM to analyze failures
# Then routes back to generate_action with diagnosis in context
workflow.add_conditional_edges(
    "diagnose_error",
    route_after_diagnosis,
    {
        "generate_action": "generate_action",  # Try again with diagnosis
        "request_help_interrupt": "request_help_interrupt",
        "END": END,
    },
)
```

### Python Path Configuration

The project uses a custom package structure where `agent`, `api`, and `shared` are defined as packages in `pyproject.toml`:
```python
packages = [
    { include = "agent", from = "apps/agent/src" },
    { include = "api", from = "apps/api/src" },
    { include = "shared", from = "packages/shared/src" }
]
```

### API Usage

The FastAPI API now uses a single supervisor graph call instead of sequential orchestration:

```python
# OLD (Sequential Automation):
manager_result = await manager_graph.ainvoke(...)
planner_result = await planner_graph.ainvoke(...)
programmer_result = await programmer_graph.ainvoke(...)
reviewer_result = await reviewer_graph.ainvoke(...)

# NEW (Agentic):
result = await supervisor_graph.ainvoke(supervisor_state)
# Supervisor handles all routing, feedback loops, retries internally
```

### Tool Implementation

Tools are LangChain tools using the `@tool` decorator:

```python
from langchain_core.tools import tool

@tool
def validate_code(code: str) -> str:
    """Validate C# NX Open code for syntax errors and best practices."""
    # Implementation...
    return validation_results
```

Agents autonomously decide when to use tools based on their task.

## Code Quality Configuration

- **Black**: Line length 100, Python 3.11 target
- **Ruff**: Line length 100, selects E, F, I, N, W rules
- **mypy**: Strict mode enabled with Python 3.11
- **pytest**: Async mode auto (configured for async tests)

## Environment Variables

Required in `.env`:
- `OPENAI_API_KEY`: OpenAI API key for GPT-4o access

Check `.env.example` for template.

## API Endpoints

- `GET /`: Web UI (HTML interface)
- `POST /generate`: Generate code from rules text (returns job_id)
- `POST /upload`: Upload rules file (returns job_id)
- `GET /status/{job_id}`: Check job status (includes revision_count, iteration_history)
- `GET /code/{job_id}`: Download generated .cs file
- `GET /jobs`: List all jobs

## Agentic Workflow Benefits

**Compared to the previous sequential automation:**

1. **Self-Correction**: Agent validates its own code and fixes errors autonomously
2. **Adaptive Behavior**: Uses tools based on need (searches docs when uncertain)
3. **Quality Assurance**: Reviewer-Programmer feedback loop ensures code quality
4. **Error Recovery**: Diagnoses failures and retries with fixes
5. **Transparency**: Iteration history tracks all attempts and decisions
6. **Help Requests**: Agent knows when it's stuck and asks for human help
7. **Plan Evolution**: Agent can update plan mid-execution if needed

## Extending the System

### Adding New Tools

1. Create tool in `apps/agent/src/tools/` using `@tool` decorator
2. Import and bind to LLM in graph nodes
3. Add to tools list in `__init__.py`

Example:
```python
@tool
def compile_csharp(code: str) -> str:
    """Compile C# code and return compilation errors."""
    # Use Roslyn or external compiler
    return compilation_results
```

### Adding Conditional Edges to Planner

The Planner graph could be enhanced with:
- Plan update tool
- Conditional routing for plan revision
- Feedback from Programmer when plan is insufficient

### Implementing True Human-in-the-Loop

Replace `request_help_interrupt` placeholder with:
```python
graph = workflow.compile(interrupt_before=["request_help_interrupt"])

# Then use
config = {"configurable": {"thread_id": job_id}}
result = await graph.ainvoke(state, config)

# Handle interrupts
if graph.get_state(config).next:
    # Resume after human provides input
    await graph.ainvoke(Command(resume=human_response), config)
```

### Changing LLM Models

Edit the model string in node files:
```python
llm = ChatOpenAI(model="gpt-4-turbo", temperature=0)  # or "gpt-3.5-turbo"
```

## Key Differences from Open SWE

While inspired by Open SWE, this implementation:
- Uses Python instead of TypeScript
- Focuses on C# code generation instead of software engineering
- Has simpler tool set (no file system operations)
- Manager/Planner are still mostly linear (Open SWE has more conditional routing there)
- Programmer/Reviewer implement the core agentic patterns

The Programmer graph closely follows Open SWE's patterns:
- Conditional edges for routing
- Tool autonomy with `bind_tools`
- Feedback loops for iteration
- Error diagnosis and recovery
- Human-in-the-loop capability

## Troubleshooting

**Import Errors:**
- Ensure you're running from the project root
- Check that all packages are installed: `poetry install`

**API Key Errors:**
- Verify your `.env` file has `OPENAI_API_KEY` set
- Check the key is valid and has sufficient credits

**Infinite Loops:**
- Max iterations enforced in Programmer (5) and Reviewer (3)
- Supervisor tracks revision count
- Check `iteration_history` in job status for debugging

**Tool Not Being Used:**
- Check tool is bound to LLM in node
- Verify tool is in tools list
- Review agent's system prompt - does it mention the tool?
