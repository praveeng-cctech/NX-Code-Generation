#!/usr/bin/env python3
"""Test that imports work successfully."""

import sys
import os
from pathlib import Path

# Path setup
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "apps" / "agent" / "src"))
sys.path.insert(0, str(project_root / "apps" / "api" / "src"))
sys.path.insert(0, str(project_root / "packages" / "shared" / "src"))

from dotenv import load_dotenv
load_dotenv()

print("✅ Environment loaded")

# Test import
from graphs.supervisor.graph import graph as supervisor_graph

print(f"✅ Successfully imported supervisor graph!")
print(f"   Graph name: {supervisor_graph.name}")
print(f"   Graph type: {type(supervisor_graph)}")
print("\n🎉 Import test passed! The script is ready to run.")
print("\nTo run the full test:")
print("  ./run_test.sh")
print("\nOr manually:")
print("  source venv/bin/activate")
print("  python quick_test.py")
