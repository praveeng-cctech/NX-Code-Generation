#!/usr/bin/env python3
"""
Quick test - Uses EXACT same path setup as run.py (which works).
This is the simplest way to test the agent standalone.
"""

import sys
import os
from pathlib import Path

# EXACT copy of path setup from run.py (lines 8-21)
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

# Load environment (same as run.py lines 24-34)
from dotenv import load_dotenv
load_dotenv()

if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "your_openai_api_key_here":
    print("❌ ERROR: Please set your OPENAI_API_KEY in the .env file")
    print("\nSteps:")
    print("1. Edit .env file")
    print("2. Replace 'your_openai_api_key_here' with your actual OpenAI API key")
    print("3. Get your API key from: https://platform.openai.com/api-keys")
    sys.exit(1)

print("✅ Environment loaded successfully")
print(f"📍 Project root: {project_root}")

# NOW we can import - after path setup
import asyncio
# Import using the same path as apps/api/src/main.py uses
from graphs.supervisor.graph import graph as supervisor_graph

async def main():
    """Run a simple test of the supervisor graph."""

    print("\n" + "="*70)
    print("🧪 QUICK AGENT TEST")
    print("="*70)
    print("\nThis will run the full agent system:")
    print("  Init → Planner → Programmer → Reviewer")
    # print("\nUsing test rule: 'All holes must have minimum diameter of 5mm'")
    print("\nNote: This will make real OpenAI API calls and may take 1-2 minutes.")

    proceed = input("\nProceed? (y/n): ").strip().lower()
    if proceed != 'y':
        print("Cancelled.")
        return

    print("\n🚀 Running agent system...")

    # Minimal test state
    initial_state = {
        "messages": [],
        "rules_text": """Holes/Slots

A. Hole should be placed at least 2 times the material thickness plus radius of the bend from the bend edge to the tangent of the hole

B. A Slot should be placed at least 2.5 times the material thickness plus 2 times radius of the bend from the bend edge to the center of the slot

C. Hole to hole distance should be at least 2 times material thickness plus diameter of hole from the center of the holes""",
        "rules": [],
        "error": None,
        "context_notes": [],
        "iteration_history": [],
        "job_id": "quick_test_001",
        "request_type": "generate_code",
        "stage": "init",  # Start with init, not manager
        "programmer_revision_count": 0,
        "graph_ticks": 0,
        "max_graph_ticks": 150,  # Increased to allow more iterations with feedback loops
        "stuck_count": 0,  # Initialize stuck detection
        "previous_issues": None
    }

    # Add breakpoint here if you want to debug
    # import pdb; pdb.set_trace()

    print("🚀 Running agent system...")

    # Configure with higher recursion limit for complex agentic workflows
    config = {
        "recursion_limit": 50,  # Higher limit needed for nested graphs (Supervisor→Planner→Programmer→Reviewer)
    }

    result = await supervisor_graph.ainvoke(initial_state, config)

    # Log final result
    try:
        from utils.iteration_logger import get_logger
        logger = get_logger()
        
        if result.get('generated_code'):
            code = result['generated_code']
            logger.log_final_result(
                success=True,
                message=f"Successfully generated {code.class_name} with {len(code.methods)} methods"
            )
        else:
            logger.log_final_result(
                success=False,
                message=f"Failed: {result.get('error', 'Unknown error')}"
            )
    except Exception as e:
        print(f"Failed to log final result: {e}")

    print("\n" + "="*70)
    print("✅ EXECUTION COMPLETED")
    print("="*70)

    # Show results
    if result.get('error'):
        print(f"\n❌ Error: {result['error']}")
        return

    print(f"\n📊 Results:")
    print(f"   Rules parsed: {len(result.get('rules', []))}")
    print(f"   Final stage: {result.get('stage')}")
    print(f"   Revision count: {result.get('programmer_revision_count', 0)}")

    if result.get('generated_code'):
        code = result['generated_code']
        print(f"\n💻 Generated Code:")
        print(f"   Class: {code.class_name}")
        print(f"   Methods: {', '.join(code.methods)}")
        print(f"   Lines: {len(code.code.splitlines())}")
        print(f"\n   Code Preview (first 20 lines):")
        print("   " + "-"*66)
        for i, line in enumerate(code.code.splitlines()[:20], 1):
            print(f"   {i:3d} | {line}")
        if len(code.code.splitlines()) > 20:
            print(f"   ... ({len(code.code.splitlines()) - 20} more lines)")
        print("   " + "-"*66)
    else:
        print("\n❌ No code was generated")

    print("\n✨ Test completed!\n")

if __name__ == "__main__":
    asyncio.run(main())
