# Import Path Fix

## The Problem

The error `ModuleNotFoundError: No module named 'agent'` occurs because Python can't find the `agent` module.

## The Solution

Use the existing `run.py` script's path setup as the template. Here's the correct way:

```python
import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "apps" / "agent" / "src"))
sys.path.insert(0, str(project_root / "apps" / "api" / "src"))
sys.path.insert(0, str(project_root / "packages" / "shared" / "src"))
```

## Easiest Solution: Use the Existing Script

Instead of the new test scripts, **use the existing infrastructure**:

### Option 1: Modify `run.py` (Recommended)

The project already has `run.py` that handles all the imports correctly. You can modify it to run tests instead of the API server.

Create a copy for testing:
```bash
cp run.py test_with_correct_imports.py
```

Then edit it to call the supervisor graph instead of starting the API server.

### Option 2: Use Python Module Execution

Run scripts as modules:
```bash
cd /mnt/d/nx-code-generator
python -m apps.agent.src.graphs.supervisor.graph
```

## Working Example

Here's a minimal working test that you can save as `quick_test.py` in the project root:

```python
#!/usr/bin/env python3
import sys
import os
from pathlib import Path

# Use EXACT same setup as run.py
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "apps" / "agent" / "src"))
sys.path.insert(0, str(project_root / "apps" / "api" / "src"))
sys.path.insert(0, str(project_root / "packages" / "shared" / "src"))

os.environ['PYTHONPATH'] = os.pathsep.join([
    str(project_root),
    str(project_root / "apps" / "agent" / "src"),
    str(project_root / "apps" / "api" / "src"),
    str(project_root / "packages" / "shared" / "src"),
])

from dotenv import load_dotenv
load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    print("Set OPENAI_API_KEY in .env")
    sys.exit(1)

# NOW imports will work
import asyncio
from agent.graphs.supervisor.graph import graph as supervisor_graph

async def main():
    print("Testing graph import...")
    print(f"Graph name: {supervisor_graph.name}")
    print("✅ Success! Graph imported correctly")

if __name__ == "__main__":
    asyncio.run(main())
```

Save this and run:
```bash
python quick_test.py
```

This should work because it uses the exact same path setup as `run.py`.
