#!/usr/bin/env python3
"""
SIMPLEST POSSIBLE TEST - Just run the supervisor graph.

Use this for:
- Quick testing
- Understanding graph.compile()
- Seeing the full execution
"""

import sys
import os
from pathlib import Path
import asyncio

# Setup paths - CRITICAL ORDER!
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "apps" / "agent" / "src"))
sys.path.insert(0, str(project_root / "apps" / "api" / "src"))
sys.path.insert(0, str(project_root / "packages" / "shared" / "src"))

# Also set PYTHONPATH
os.environ['PYTHONPATH'] = os.pathsep.join([
    str(project_root),
    str(project_root / "apps" / "agent" / "src"),
    str(project_root / "apps" / "api" / "src"),
    str(project_root / "packages" / "shared" / "src"),
])

from dotenv import load_dotenv
load_dotenv()

# Check API key
if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "your_openai_api_key_here":
    print("❌ Set OPENAI_API_KEY in .env file")
    print("Get your key from: https://platform.openai.com/api-keys")
    sys.exit(1)

print("✅ Environment loaded")

# Import graph - MUST be after path setup
from agent.graphs.supervisor.graph import graph as supervisor_graph


async def main():
    """Run the simplest possible test."""

    print("🚀 Running agent system...\n")

    # Minimal input
    result = await supervisor_graph.ainvoke({
        "messages": [],
        "rules_text": "All holes must have minimum diameter of 5mm",
        "rules": [],
        "error": None,
        "context_notes": [],
        "iteration_history": [],
        "job_id": "test",
        "request_type": "generate_code",
        "stage": "manager",
        "programmer_revision_count": 0,
    })

    print("✅ Completed!\n")

    # Show result
    if result.get('generated_code'):
        print("Generated code:")
        print(result['generated_code'].code)
    else:
        print("No code generated")
        print(f"Error: {result.get('error')}")


if __name__ == "__main__":
    # Add breakpoint here to debug
    # import pdb; pdb.set_trace()

    asyncio.run(main())
