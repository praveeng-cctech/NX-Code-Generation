# 🎯 Running Agents Standalone (Without UI/API)

## ✅ YES! You Can Run Agents Standalone

The agent system is **completely decoupled** from the API and UI. You can run it directly for debugging and testing.

---

## 🚀 Quick Start

### 1️⃣ Simplest Test (One Command)
```bash
python simple_test.py
```
- Runs full agent system with minimal input
- Shows generated code
- **Good for:** Quick verification the system works

### 2️⃣ Step-by-Step Debugging (RECOMMENDED)
```bash
python debug_agent_step_by_step.py
```
- Pauses after each agent
- Shows state transformations
- Perfect for understanding data flow
- **Good for:** Learning how agents communicate

### 3️⃣ Full Standalone Test
```bash
python test_agent_standalone.py
```
- Menu-driven interface
- Test full system or individual agents
- Detailed output
- **Good for:** Comprehensive testing

---

## 📚 Files Created for You

| File | Purpose | Use When |
|------|---------|----------|
| `simple_test.py` | Minimal agent run | Quick testing |
| `debug_agent_step_by_step.py` | Interactive debugging | Learning the system |
| `test_agent_standalone.py` | Comprehensive test | Testing specific scenarios |
| `DEBUG_GUIDE.md` | Complete guide | Need debugging help |

---

## 🔧 Setup Requirements

### 1. Environment Variables
Create/edit `.env` file:
```bash
OPENAI_API_KEY=sk-your-actual-key-here
```

### 2. Dependencies (if not installed)
```bash
# Option 1: Poetry
poetry install

# Option 2: Pip
pip install -r requirements.txt

# Option 3: Use existing venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
```

### 3. Verify Setup
```bash
python -c "from agent.graphs.supervisor.graph import graph; print('✅ Ready!')"
```

---

## 📖 Understanding `graph.compile()`

You asked about this line in supervisor/graph.py:
```python
graph = workflow.compile()  # Line 215
```

### What It Does:
1. **Takes the workflow definition** (nodes + edges)
2. **Validates the graph** structure (no cycles where not allowed, all nodes reachable)
3. **Creates executable graph** that can be invoked
4. **Returns compiled graph** object with `.ainvoke()` method

### Before Compile:
```python
workflow = StateGraph(SupervisorState)  # Just a definition
workflow.add_node("run_manager", run_manager)
workflow.add_edge(START, "run_manager")
# Can't run yet!
```

### After Compile:
```python
graph = workflow.compile()  # Now executable!
result = await graph.ainvoke(initial_state)  # Can run!
```

### It's Like:
- **Before compile:** Blueprint/recipe
- **After compile:** Actual executable machine
- Similar to compiling code: source → binary

---

## 🎯 How to Debug Line by Line

### Method 1: Python Debugger
```bash
python -m pdb simple_test.py
```

**Commands:**
- `n` - Next line
- `s` - Step into function
- `c` - Continue
- `l` - List code
- `p variable` - Print variable
- `q` - Quit

### Method 2: Breakpoints in Code
```python
# Add this line where you want to pause
import pdb; pdb.set_trace()

# Example:
async def main():
    result = await supervisor_graph.ainvoke(state)
    import pdb; pdb.set_trace()  # Pause here
    print(result)
```

### Method 3: VS Code Debugger
1. Open `debug_agent_step_by_step.py`
2. Click left margin to add breakpoint (red dot)
3. Press F5 to start debugging
4. Use debug controls (Step Over, Step Into, Continue)

### Method 4: Print Debugging
```python
# Simple but effective
print(f"DEBUG: stage={state['stage']}")
print(f"DEBUG: has_code={bool(state.get('generated_code'))}")
```

---

## 🔍 What Each Script Does

### `simple_test.py`
```python
# Just this:
result = await supervisor_graph.ainvoke(initial_state)
print(result['generated_code'].code)
```
- Minimal code
- Fast execution
- See full agent flow
- Add breakpoints easily

### `debug_agent_step_by_step.py`
```python
# Runs each graph individually:
manager_result = await manager_graph.ainvoke(manager_state)
print_state(manager_result)  # Pause and inspect
input("Press Enter...")

planner_result = await planner_graph.ainvoke(planner_state)
print_state(planner_result)  # Pause and inspect
# ... etc
```
- Educational
- See each agent's input/output
- Understand state transformations
- Perfect for learning

### `test_agent_standalone.py`
```python
# Full featured:
- Menu system
- Test full workflow or individual agents
- Detailed output
- Iteration history
- Feedback loop metrics
```
- Professional testing
- Production-like output
- Good for validation

---

## 🎓 Learning Path

### Day 1: Understand the Flow
```bash
python debug_agent_step_by_step.py
```
- Run this multiple times
- Read the state at each pause
- See how data flows between agents

### Day 2: Understand Routing
Add breakpoints in routing functions:
- `supervisor/graph.py:133` - Main routing
- `programmer/graph.py:15` - Agent routing

### Day 3: Understand Nodes
Add breakpoints in node functions:
- `programmer/nodes.py` - See LLM calls
- `tools/validate_code_tool.py` - See tools

### Day 4: Understand State
Print state at every step:
```python
def debug_state(state):
    for key, value in state.items():
        print(f"{key}: {type(value)} = {value}")
```

---

## 💡 Pro Tips

### 1. Start Small
```python
# Test just Manager graph
from agent.graphs.manager.graph import graph as manager_graph
result = await manager_graph.ainvoke(manager_state)
```

### 2. Use Print Statements
```python
# Before complex operations
print(f"\n{'='*60}\nCalling Programmer with:")
print(f"  Plan: {state['plan'].strategy[:50]}...")
print(f"  Iteration: {state['iteration']}")
```

### 3. Watch the State
```python
# The state dict controls everything
print(f"Stage: {state.get('stage')}")  # Where are we?
print(f"Needs revision: {state.get('needs_revision')}")  # Will we loop?
print(f"Has code: {bool(state.get('generated_code'))}")  # Did programmer succeed?
```

### 4. Test Incrementally
```python
# Don't run the full system at first
# Test each component:

# 1. Test state creation
state = {"messages": [], "rules_text": "test", ...}
print(f"State valid: {all(k in state for k in required_keys)}")

# 2. Test individual graph
result = await manager_graph.ainvoke(state)

# 3. Test routing
next_node = route_supervisor(state)
print(f"Routes to: {next_node}")

# 4. Finally test full system
result = await supervisor_graph.ainvoke(state)
```

---

## 🐛 Common Issues

### Import Error
```
ModuleNotFoundError: No module named 'agent'
```
**Fix:** Run from project root, or check sys.path setup in script

### API Key Error
```
openai.AuthenticationError
```
**Fix:** Set `OPENAI_API_KEY` in `.env` file

### Async Error
```
RuntimeError: no running event loop
```
**Fix:** Use `asyncio.run(main())`, not just `main()`

### State Type Error
```
KeyError: 'stage'
```
**Fix:** Ensure all required state fields are in initial state

---

## 🎯 Next Steps

1. **Run the step-by-step script:**
   ```bash
   python debug_agent_step_by_step.py
   ```

2. **Read state at each step** - Understand transformations

3. **Add breakpoints** in routing functions

4. **Read the code** in this order:
   - `types.py` - Data structures
   - `supervisor/graph.py` - Orchestration
   - `programmer/graph.py` - Complex routing
   - `programmer/nodes.py` - LLM integration

5. **Experiment!** Change test rules, add print statements, step through with debugger

---

## 📞 Quick Reference

```bash
# Quick test
python simple_test.py

# Learn the system
python debug_agent_step_by_step.py

# Full test
python test_agent_standalone.py

# With debugger
python -m pdb simple_test.py

# Check setup
python -c "from agent.graphs.supervisor.graph import graph; print('✅')"
```

---

**You're ready to debug! Start with `debug_agent_step_by_step.py` 🚀**
