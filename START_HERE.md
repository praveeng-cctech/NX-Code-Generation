# 🎯 START HERE - Running Agent Standalone

## ⚡ Fastest Way to Run

**Option 1: Use the script**
```bash
./run_test.sh
```

**Option 2: Manual commands**
```bash
source venv/bin/activate
python quick_test.py
```

That's it! The agent will run without the UI/API.

---

## 📚 What You Asked For

### ✅ "Can I run the agent standalone without UI/API?"
**Yes!** Use `quick_test.py`

### ✅ "How do I debug line by line?"
**Add this to `quick_test.py` at line 70:**
```python
import pdb; pdb.set_trace()
```
Then run normally. Use `n` (next), `s` (step into), `c` (continue).

### ✅ "What does `graph.compile()` do?"
It converts the workflow definition into an executable graph:
- **Before compile:** Just a blueprint (nodes + edges)
- **After compile:** Can call `graph.ainvoke(state)` to run it
- Like compiling source code → executable binary

---

## 📁 Files Created for You

| File | What It Does |
|------|--------------|
| ✅ **`quick_test.py`** | **Main test script** - Use this! |
| ✅ **`run_test.sh`** | **Bash script** - Activates venv & runs test |
| 📖 `RUN_INSTRUCTIONS.md` | Detailed step-by-step guide |
| 📖 `RUNNING_STANDALONE.md` | Complete documentation |
| 📖 `DEBUG_GUIDE.md` | How to debug effectively |
| 🔧 `test_imports_only.py` | Diagnostic tool (if imports fail) |

---

## 🎓 Learning Path

### Day 1: See It Work
```bash
./run_test.sh
```
Watch the full agent execution. See generated code.

### Day 2: Understand Flow
Read in this order:
1. `packages/shared/src/types.py` - Data structures
2. `apps/agent/src/graphs/supervisor/graph.py` - Orchestration
3. Focus on `route_supervisor()` function (line 133)

### Day 3: Debug It
Add breakpoint in `quick_test.py`:
```python
import pdb; pdb.set_trace()  # Line 70
result = await supervisor_graph.ainvoke(initial_state)
```

Step through execution:
- See state changes
- Watch routing decisions
- Understand feedback loops

### Day 4: Study Complexity
Deep dive into Programmer graph:
- `apps/agent/src/graphs/programmer/graph.py`
- Multiple routing functions
- Tool autonomy
- Error recovery loops

---

## 🔍 Key Concepts Explained

### 1. graph.compile() (Your Question)

**Location:** `apps/agent/src/graphs/supervisor/graph.py:215`

```python
workflow = StateGraph(SupervisorState)
workflow.add_node("run_manager", run_manager)
workflow.add_edge(START, "run_manager")
workflow.add_conditional_edges(...)

graph = workflow.compile()  # ← HERE
```

**What happens:**
1. Validates graph structure (no invalid loops, all nodes reachable)
2. Creates execution engine
3. Sets up state management
4. Returns executable graph with `.ainvoke()` method

**Before:**
```python
workflow  # Definition only, can't run
```

**After:**
```python
graph = workflow.compile()
result = await graph.ainvoke(state)  # NOW can execute!
```

### 2. Agentic Architecture

**Not automation - true agentic behavior:**
- ✅ Conditional routing based on runtime state
- ✅ Feedback loops (Reviewer → Programmer)
- ✅ Tool autonomy (agents choose tools)
- ✅ Error recovery and retry logic
- ✅ Self-modification (agents update plans)

**Key Pattern:**
```python
# Dynamic routing - not fixed sequence!
def route_supervisor(state):
    if state["needs_revision"]:
        return "run_programmer"  # Loop back!
    return "END"
```

### 3. State-Driven Flow

State fields control routing:
- `stage` - Which agent runs next
- `needs_revision` - Triggers feedback loop
- `iteration` - Controls retry limit
- `validation_errors` - Drives error recovery

---

## 🎯 Your Questions Answered

### "How to read this code?"
**Reading order:**
1. Data structures (`types.py`)
2. Orchestration (`supervisor/graph.py`)
3. Individual agents (`manager/`, `planner/`, etc.)
4. Complex agent (`programmer/graph.py`)
5. Tool integration (`tools/`)

### "Where to start?"
**Start with:** `packages/shared/src/types.py`
**Then:** `apps/agent/src/graphs/supervisor/graph.py:133-151`

### "How to debug?"
**Best method:**
```python
# In quick_test.py
import pdb; pdb.set_trace()
result = await supervisor_graph.ainvoke(initial_state)
```

Commands: `n` (next), `s` (step), `c` (continue), `p var` (print)

### "Can I test without UI/API?"
**Yes!** That's what `quick_test.py` is for.

---

## ⚡ Quick Start Commands

```bash
# Test it works
./run_test.sh

# Or manually
source venv/bin/activate
python quick_test.py

# With debugger
source venv/bin/activate
python -m pdb quick_test.py

# Check environment
source venv/bin/activate
python -c "import langgraph; print('✅ Ready')"
```

---

## 🐛 If Something Fails

### 1. Import Errors
```bash
source venv/bin/activate
which python  # Should show venv/bin/python
```

### 2. Missing Dependencies
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### 3. API Key Error
Edit `.env`:
```bash
OPENAI_API_KEY=sk-your-actual-key-here
```

### 4. Still Not Working?
Run diagnostics:
```bash
python test_imports_only.py
```

---

## 🎉 You're Ready!

**To run the agent standalone:**
```bash
./run_test.sh
```

**To debug line by line:**
```bash
# Edit quick_test.py, add breakpoint at line 70:
import pdb; pdb.set_trace()

# Then run:
./run_test.sh
```

**To understand the code:**
Read in this order:
1. `types.py` - Data structures
2. `supervisor/graph.py` - Routing
3. `programmer/graph.py` - Complexity

---

**Everything is ready. Just run `./run_test.sh` to begin!** 🚀
