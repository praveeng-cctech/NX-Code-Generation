# 🔬 Agent Debugging Guide

## Quick Start - Run Agent Without UI/API

### Option 1: Full Agent System Test
```bash
python test_agent_standalone.py
```
- Runs complete Supervisor → Manager → Planner → Programmer → Reviewer
- Shows results at the end
- Good for end-to-end testing

### Option 2: Step-by-Step Debugging (RECOMMENDED)
```bash
python debug_agent_step_by_step.py
```
- Runs each agent individually with pauses
- Shows state after each step
- Perfect for understanding data flow
- **Best for learning the system**

### Option 3: Python Debugger
```bash
python -m pdb debug_agent_step_by_step.py
```
- Full debugger control
- Set breakpoints, step through code
- Inspect variables at runtime

### Option 4: IDE Debugging
Open `debug_agent_step_by_step.py` in VS Code/PyCharm and:
1. Set breakpoints in the script
2. Run with debugger (F5 in VS Code)
3. Step through execution

---

## 📍 Where to Add Breakpoints

### In the Test Scripts

**debug_agent_step_by_step.py:**
```python
# Line ~90 - Before Manager runs
import pdb; pdb.set_trace()
manager_result = await manager_graph.ainvoke(manager_state)

# Line ~130 - Before Planner runs
import pdb; pdb.set_trace()
planner_result = await planner_graph.ainvoke(planner_state)

# Line ~170 - Before Programmer runs (MOST INTERESTING!)
import pdb; pdb.set_trace()
programmer_result = await programmer_graph.ainvoke(programmer_state)
```

### In the Agent Code

**Supervisor routing (apps/agent/src/graphs/supervisor/graph.py):**
```python
# Line 133 - See routing decisions
def route_supervisor(state: SupervisorState):
    import pdb; pdb.set_trace()  # ADD THIS
    stage = state.get("stage", "manager")
    ...

# Line 117 - See feedback loop trigger
if result.get("needs_revision"):
    import pdb; pdb.set_trace()  # ADD THIS
    next_stage = "programmer"
```

**Programmer routing (apps/agent/src/graphs/programmer/graph.py):**
```python
# Line 15 - See tool vs code routing
def route_after_generate(state: ProgrammerGraphState):
    import pdb; pdb.set_trace()  # ADD THIS
    if state.get("error"):
        return "diagnose_error"
```

**Programmer nodes (apps/agent/src/graphs/programmer/nodes.py):**
```python
# In generate_action node - See LLM with tools
async def generate_action(state: ProgrammerGraphState):
    import pdb; pdb.set_trace()  # ADD THIS
    # See tool binding and LLM call
```

---

## 🎯 Debugging Workflow

### 1. Understand Data Flow
```bash
python debug_agent_step_by_step.py
```
- Run this FIRST
- See what each agent receives and produces
- Understand state transformations

### 2. Deep Dive into Routing
Add breakpoints in:
- `supervisor/graph.py:133` - Routing function
- `programmer/graph.py:15-116` - All routing functions

### 3. Inspect Tool Usage
Add breakpoints in:
- `programmer/nodes.py` - `generate_action` function
- `tools/validate_code_tool.py` - See tool execution

### 4. Trace Feedback Loops
Add breakpoint at:
- `supervisor/graph.py:117` - Reviewer → Programmer loop
- Watch `needs_revision` flag change

---

## 🧪 Testing Specific Components

### Test Individual Graph
Edit `test_agent_standalone.py`, use the `test_individual_graph()` function:

```python
# Test just Manager
from agent.graphs.manager.graph import graph as manager_graph

result = await manager_graph.ainvoke(manager_state)
```

### Test Individual Node
```python
# Test a single node function
from agent.graphs.programmer.nodes import generate_action

state = {...}  # Your test state
result = await generate_action(state)
```

### Test Routing Function
```python
# Test routing logic without running graph
from agent.graphs.programmer.graph import route_after_generate

test_state = {
    "error": None,
    "messages": [...]
}

next_node = route_after_generate(test_state)
print(f"Routes to: {next_node}")
```

---

## 📊 Inspecting State

### In Python Debugger (pdb):
```python
# When at breakpoint:
(Pdb) state.keys()              # See all state keys
(Pdb) state['stage']            # Check current stage
(Pdb) state.get('rules', [])    # Get rules list
(Pdb) len(state['messages'])    # Message count
(Pdb) state['plan'].strategy    # Access nested objects
```

### Print State Helper
```python
# Add to your code:
def debug_state(state, msg="STATE"):
    print(f"\n{'='*60}\n{msg}\n{'='*60}")
    for key, value in state.items():
        if key != 'messages':  # Skip long message list
            print(f"{key}: {value}")
    print("="*60)

# Use it:
debug_state(state, "AFTER MANAGER")
```

---

## 🔍 Common Debugging Scenarios

### Scenario 1: "Why did it route to X instead of Y?"
**Debug:**
```python
# Add to routing function
def route_supervisor(state):
    print(f"DEBUG: stage={state.get('stage')}")
    print(f"DEBUG: needs_revision={state.get('needs_revision')}")
    import pdb; pdb.set_trace()
    # Step through routing logic
```

### Scenario 2: "What tools did Programmer use?"
**Debug:**
```python
# In programmer/nodes.py, after LLM call
response = await llm_with_tools.ainvoke(messages)

# Add this:
if hasattr(response, 'tool_calls') and response.tool_calls:
    print(f"DEBUG: Tools called: {[tc['name'] for tc in response.tool_calls]}")
    import pdb; pdb.set_trace()
```

### Scenario 3: "Why did validation fail?"
**Debug:**
```python
# In tools/validate_code_tool.py
@tool
def validate_code(code: str) -> str:
    print(f"DEBUG: Validating code:\n{code[:100]}...")
    import pdb; pdb.set_trace()
    # Step through validation
```

### Scenario 4: "How many times did Programmer retry?"
**Debug:**
```python
# Check iteration_history in final state
for record in result['iteration_history']:
    print(f"Iteration {record.iteration_number}: {record.action}")
```

---

## 📝 Debugging Checklist

Before debugging, check:
- [ ] `.env` file has valid `OPENAI_API_KEY`
- [ ] Virtual environment activated (if using one)
- [ ] All imports resolve correctly
- [ ] You understand the state flow (run `debug_agent_step_by_step.py` first)

While debugging:
- [ ] Add `import pdb; pdb.set_trace()` at key points
- [ ] Print state before/after each agent
- [ ] Check routing function logic
- [ ] Inspect LLM responses
- [ ] Watch for `needs_revision`, `error`, `iteration` fields

---

## 🎓 Learning Path

1. **Start here:** Run `debug_agent_step_by_step.py` - See the big picture
2. **Understand state:** Read state at each pause, see transformations
3. **Study routing:** Add breakpoints in routing functions
4. **Inspect nodes:** See what each node actually does
5. **Follow messages:** Track LLM conversation through `messages` field
6. **Watch tools:** See when and why tools are called
7. **Trace loops:** Follow feedback loops (Reviewer → Programmer)

---

## 🚀 Quick Commands

```bash
# Run standalone test
python test_agent_standalone.py

# Step-by-step with pauses
python debug_agent_step_by_step.py

# With Python debugger
python -m pdb debug_agent_step_by_step.py

# Check if environment is ready
python -c "import agent.graphs.supervisor.graph; print('✅ Imports work')"

# Test individual graph import
python -c "from agent.graphs.manager.graph import graph; print('✅ Manager graph loaded')"
```

---

## 💡 Pro Tips

1. **Start simple:** Debug Manager first (simplest agent), then Planner, then Programmer
2. **Use print statements:** Sometimes simpler than debugger for async code
3. **Check LangSmith:** Set `LANGCHAIN_TRACING_V2=true` to see detailed traces
4. **Read graph definitions:** Understanding `graph.py` files shows you the flow
5. **State is everything:** The state dict drives all routing decisions
6. **Messages accumulate:** `messages` field grows with each agent's LLM calls
7. **Async is tricky:** Use `asyncio.run()` for testing async functions

---

## 🆘 Troubleshooting

**Import errors:**
```bash
# Check Python path
python -c "import sys; print('\n'.join(sys.path))"

# Should include project root and src directories
```

**LLM not responding:**
- Check `.env` has `OPENAI_API_KEY`
- Verify key is valid: `echo $OPENAI_API_KEY`
- Check OpenAI API status

**Graph compilation errors:**
- Check for circular imports
- Verify all state types are properly defined
- Look for typos in node names

**State errors:**
- Required fields missing? Check state type definitions in `types.py`
- Type mismatches? Pydantic will show clear errors

---

Happy debugging! 🐛🔨
