#!/usr/bin/env python3
"""
Test if imports work correctly - NO dependencies needed.
This just tests the path setup.
"""

import sys
import os
from pathlib import Path

# Same path setup as run.py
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

print("🔍 Testing imports...")
print(f"📍 Project root: {project_root}")
print(f"\n📦 Python path:")
for p in sys.path[:5]:
    print(f"   - {p}")

print("\n" + "="*70)
print("Test 1: Import types")
print("="*70)
try:
    from packages.shared.src.types import GraphState, ValidationRule
    print("✅ Successfully imported types")
    print(f"   - GraphState: {GraphState}")
    print(f"   - ValidationRule: {ValidationRule}")
except Exception as e:
    print(f"❌ Failed: {e}")

print("\n" + "="*70)
print("Test 2: Import supervisor graph")
print("="*70)
try:
    from agent.graphs.supervisor.graph import graph as supervisor_graph
    print("✅ Successfully imported supervisor graph")
    print(f"   - Graph name: {supervisor_graph.name}")
    print(f"   - Graph type: {type(supervisor_graph)}")
except Exception as e:
    print(f"❌ Failed: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*70)
print("Test 3: Import individual graphs")
print("="*70)
try:
    from agent.graphs.manager.graph import graph as manager_graph
    from agent.graphs.planner.graph import graph as planner_graph
    from agent.graphs.programmer.graph import graph as programmer_graph
    from agent.graphs.reviewer.graph import graph as reviewer_graph
    print("✅ Successfully imported all agent graphs")
    print(f"   - Manager: {manager_graph.name}")
    print(f"   - Planner: {planner_graph.name}")
    print(f"   - Programmer: {programmer_graph.name}")
    print(f"   - Reviewer: {reviewer_graph.name}")
except Exception as e:
    print(f"❌ Failed: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*70)
print("✅ IMPORT TEST COMPLETED")
print("="*70)
print("\nNext steps:")
print("1. If all tests passed, imports are working correctly!")
print("2. Install dependencies: pip install -r requirements.txt")
print("3. Then run: python quick_test.py")
