# 🚀 How to Run the Agent Standalone

## ✅ Quick Start (2 Steps)

### Step 1: Activate Virtual Environment

```bash
source venv/bin/activate
```

You should see `(venv)` appear in your prompt.

### Step 2: Run the Test

```bash
python quick_test.py
```

That's it! 🎉

---

## 📋 Full Instructions

### 1. Navigate to Project Directory
```bash
cd /mnt/d/nx-code-generator
```

### 2. Activate Virtual Environment
```bash
source venv/bin/activate
```

**Note:** On Windows use:
```bash
venv\Scripts\activate
```

### 3. Verify Setup (Optional)
```bash
# Check Python is using venv
which python
# Should show: /mnt/d/nx-code-generator/venv/bin/python

# Check if dependencies are installed
python -c "import langgraph; print('✅ LangGraph installed')"
```

### 4. Run the Standalone Test
```bash
python quick_test.py
```

This will:
- Load your `.env` file for API key
- Run the full agent system (Manager → Planner → Programmer → Reviewer)
- Show you the generated C# code
- Take 1-2 minutes (makes OpenAI API calls)

---

## 🔍 For Debugging

### Add Breakpoints

Edit `quick_test.py` at line 70:

```python
# Add this line:
import pdb; pdb.set_trace()

# Before this line:
result = await supervisor_graph.ainvoke(initial_state)
```

Then run:
```bash
python quick_test.py
```

**Debugger commands:**
- `n` - Next line
- `s` - Step into function
- `c` - Continue execution
- `l` - List source code around current line
- `p variable_name` - Print variable value
- `help` - Show all commands
- `q` - Quit debugger

### Alternative: Use Python Debugger
```bash
python -m pdb quick_test.py
```

Then:
```
(Pdb) b 70          # Set breakpoint at line 70
(Pdb) c             # Continue to breakpoint
(Pdb) s             # Step into function
```

---

## 📚 What Each File Does

| File | Purpose |
|------|---------|
| `quick_test.py` | **Main test script** - Run this! |
| `test_imports_only.py` | Test if imports work (diagnostics) |
| `RUNNING_STANDALONE.md` | Complete documentation |
| `RUN_INSTRUCTIONS.md` | This file - quick start |

---

## 🐛 Troubleshooting

### Problem: "No module named 'dotenv'" or similar

**Solution:** Make sure venv is activated:
```bash
source venv/bin/activate
which python  # Should show venv/bin/python
```

### Problem: "No module named 'agent'"

**Solution:** Run from project root:
```bash
cd /mnt/d/nx-code-generator
pwd  # Should show /mnt/d/nx-code-generator
python quick_test.py
```

### Problem: "Please set your OPENAI_API_KEY"

**Solution:** Edit `.env` file:
```bash
nano .env
# or
code .env
```

Add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-actual-key-here
```

Get key from: https://platform.openai.com/api-keys

### Problem: Dependencies not installed in venv

**Solution:** Install dependencies:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

---

## 🎯 Testing Checklist

- [ ] Navigate to `/mnt/d/nx-code-generator`
- [ ] Activate venv: `source venv/bin/activate`
- [ ] See `(venv)` in prompt
- [ ] Check `.env` has valid `OPENAI_API_KEY`
- [ ] Run: `python quick_test.py`
- [ ] Type `y` when prompted
- [ ] Wait 1-2 minutes for execution
- [ ] See generated C# code!

---

## 💡 Next Steps After Testing

Once `quick_test.py` works:

1. **Add breakpoints** - Understand the flow
2. **Modify test rules** - Try different validation requirements
3. **Study the code:**
   - `packages/shared/src/types.py` - Data structures
   - `apps/agent/src/graphs/supervisor/graph.py` - Orchestration
   - `apps/agent/src/graphs/programmer/graph.py` - Complex agent
4. **Read routing functions** - See agentic decision-making
5. **Explore tools** - `apps/agent/src/tools/` - Agent capabilities

---

## 📞 Quick Reference

```bash
# Complete workflow
cd /mnt/d/nx-code-generator
source venv/bin/activate
python quick_test.py

# With debugger
python -m pdb quick_test.py

# Deactivate venv when done
deactivate
```

---

**Ready! Just run:**
```bash
source venv/bin/activate && python quick_test.py
```
