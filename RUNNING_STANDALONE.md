# ✅ Running Agents Standalone - CORRECTED

## The Import Issue

You encountered: `ModuleNotFoundError: No module named 'agent'`

**Root cause:** The Python path setup needs to match exactly how the project is structured.

## ✅ WORKING SOLUTION

Use `quick_test.py` - it copies the **exact** path setup from `run.py` (which works).

```bash
python quick_test.py
```

This script:
- ✅ Uses the same path setup as `run.py`
- ✅ Runs the full agent system (Manager → Planner → Programmer → Reviewer)
- ✅ Shows results with code preview
- ✅ Allows adding breakpoints for debugging

## 🔧 Why The Other Scripts Had Issues

The original test scripts (`simple_test.py`, `debug_agent_step_by_step.py`) had path setup issues. **Use `quick_test.py` instead** - it's based on the working `run.py`.

## 🎯 How to Debug Line by Line

### Method 1: Add Breakpoint in quick_test.py

Edit `quick_test.py` and add this line before the graph invocation:

```python
# Line ~70 in quick_test.py
import pdb; pdb.set_trace()  # ADD THIS LINE
result = await supervisor_graph.ainvoke(initial_state)
```

Then run:
```bash
python quick_test.py
```

**Debugger commands:**
- `n` - next line
- `s` - step into function
- `c` - continue
- `l` - list code
- `p variable` - print variable
- `q` - quit

### Method 2: Python Debugger

```bash
python -m pdb quick_test.py
```

Set breakpoint at line 70:
```
(Pdb) b 70
(Pdb) c
```

### Method 3: VS Code

1. Open `quick_test.py` in VS Code
2. Click left margin at line 70 to add breakpoint (red dot appears)
3. Press `F5` to start debugging
4. Use toolbar to step through code

## 📚 Understanding graph.compile()

You asked about this (line 215 in `supervisor/graph.py`):

```python
graph = workflow.compile()
```

**What happens:**

1. **Before compile:**
   ```python
   workflow = StateGraph(SupervisorState)  # Just a definition
   workflow.add_node("run_manager", run_manager)
   workflow.add_edge(START, "run_manager")
   # Can't execute yet!
   ```

2. **After compile:**
   ```python
   graph = workflow.compile()  # Now executable
   result = await graph.ainvoke(state)  # Can run!
   ```

**Think of it as:**
- Recipe → Cooked meal
- Blueprint → Built house
- Source code → Executable binary

**What compile() does:**
- Validates the graph structure (no invalid cycles, all nodes reachable)
- Creates execution plan
- Returns object with `.ainvoke()` method
- Enables state management and message passing

## 🔍 Debugging Specific Parts

### Debug Just the Supervisor Routing

Edit `quick_test.py` or create a new file:

```python
# ... (same path setup as quick_test.py)

from agent.graphs.supervisor.graph import route_supervisor

# Test routing function
test_state = {
    "stage": "manager",
    "needs_revision": False,
}

next_node = route_supervisor(test_state)
print(f"Routes to: {next_node}")  # Should print "run_manager"
```

### Debug Individual Agents

```python
# ... (same path setup)

from agent.graphs.manager.graph import graph as manager_graph
from packages.shared.src.types import ManagerGraphState

async def test_manager():
    state: ManagerGraphState = {
        "messages": [],
        "rules_text": "All holes must be 5mm minimum",
        "rules": [],
        "error": None,
        "context_notes": [],
        "iteration_history": [],
        "request_type": "generate_code",
        "job_id": "test",
    }

    result = await manager_graph.ainvoke(state)
    print(f"Parsed {len(result['rules'])} rules")
    for rule in result['rules']:
        print(f"  - {rule.content}")

import asyncio
asyncio.run(test_manager())
```

## 📖 Reading Order for Understanding

Now that you can run the code:

1. **Run `quick_test.py`** - See it work end-to-end
2. **Add breakpoint at line 70** - Pause before graph execution
3. **Step through supervisor routing:**
   - Open `apps/agent/src/graphs/supervisor/graph.py`
   - Add breakpoint at line 133 (`route_supervisor` function)
   - Run and see routing decisions
4. **Study state transformations:**
   - Add print statements before/after each agent call
   - Watch how state changes
5. **Deep dive into Programmer:**
   - Most complex agent with tools and routing
   - `apps/agent/src/graphs/programmer/graph.py`
   - See conditional edges in action

## 🎓 Next Steps

1. **✅ First:** Run `quick_test.py` successfully
2. **🔍 Then:** Add breakpoints and step through
3. **📖 Study:** Read the code in this order:
   - `packages/shared/src/types.py` - Data structures
   - `apps/agent/src/graphs/supervisor/graph.py` - Orchestration
   - `apps/agent/src/graphs/programmer/graph.py` - Complex routing
   - `apps/agent/src/graphs/programmer/nodes.py` - LLM integration
4. **🧪 Experiment:** Modify test rules, add logging, trace execution

## 🐛 Troubleshooting

**Still getting import errors?**
```bash
# Check you're in project root
pwd  # Should show /mnt/d/nx-code-generator

# Check Python can find modules
python -c "import sys; print('\n'.join(sys.path))"
```

**API key issues?**
```bash
# Check .env file exists
ls .env

# Check key is set
grep OPENAI_API_KEY .env
```

**Graph not compiling?**
- Check all node functions are defined
- Verify routing functions return valid node names
- Look for circular dependencies

## 📞 Quick Reference

```bash
# Run standalone test (RECOMMENDED)
python quick_test.py

# With debugger
python -m pdb quick_test.py

# Check environment
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('API Key set:', bool(os.getenv('OPENAI_API_KEY')))"
```

---

**Start with `quick_test.py` - it's designed to work out of the box!** 🚀
