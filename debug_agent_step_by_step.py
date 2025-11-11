#!/usr/bin/env python3
"""
Step-by-step debugging script - Run each agent manually to understand flow.

This script breaks down the agent execution so you can:
1. See exactly what each agent does
2. Inspect state at each step
3. Understand data transformations
4. Add breakpoints between agents
"""

import sys
import os
from pathlib import Path
import asyncio
import json

# Setup paths - CRITICAL ORDER!
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "apps" / "agent" / "src"))
sys.path.insert(0, str(project_root / "apps" / "api" / "src"))
sys.path.insert(0, str(project_root / "packages" / "shared" / "src"))

# Set PYTHONPATH
os.environ['PYTHONPATH'] = os.pathsep.join([
    str(project_root),
    str(project_root / "apps" / "agent" / "src"),
    str(project_root / "apps" / "api" / "src"),
    str(project_root / "packages" / "shared" / "src"),
])

from dotenv import load_dotenv
load_dotenv()

if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "your_openai_api_key_here":
    print("❌ ERROR: Please set OPENAI_API_KEY in .env file")
    print("Get your key from: https://platform.openai.com/api-keys")
    sys.exit(1)

print("✅ Environment configured")


def print_state(state, title):
    """Pretty print state for debugging."""
    print("\n" + "="*70)
    print(f"📊 {title}")
    print("="*70)

    print(f"\n🔑 Key State Fields:")
    print(f"   Rules Text: {state.get('rules_text', 'N/A')[:50]}...")
    print(f"   Rules Count: {len(state.get('rules', []))}")
    print(f"   Error: {state.get('error', 'None')}")
    print(f"   Messages: {len(state.get('messages', []))} messages")

    if state.get('plan'):
        plan = state['plan']
        print(f"\n📐 Plan:")
        print(f"   Strategy: {plan.strategy[:60]}...")
        print(f"   Steps: {len(plan.steps)}")
        print(f"   NX APIs: {len(plan.nx_open_apis)}")

    if state.get('generated_code'):
        code = state['generated_code']
        print(f"\n💻 Generated Code:")
        print(f"   Class: {code.class_name}")
        print(f"   Methods: {code.methods}")
        print(f"   Lines: {len(code.code.splitlines())}")

    if state.get('review_feedback'):
        review = state['review_feedback']
        print(f"\n📝 Review:")
        print(f"   Approved: {review.approved}")
        print(f"   Issues: {len(review.issues)}")

    print("\n" + "-"*70)
    input("\n⏸️  Press Enter to continue...")


async def debug_step_by_step():
    """Run agents step by step with pauses."""

    print("\n" + "="*70)
    print("🔬 STEP-BY-STEP AGENT DEBUGGING")
    print("="*70)
    print("\nThis script will:")
    print("  1. Run Manager (parse rules)")
    print("  2. Run Planner (create plan)")
    print("  3. Run Programmer (generate code)")
    print("  4. Run Reviewer (review code)")
    print("\nYou'll see state after each step.")

    input("\nPress Enter to start...")

    # Import individual graphs
    from agent.graphs.manager.graph import graph as manager_graph
    from agent.graphs.planner.graph import graph as planner_graph
    from agent.graphs.programmer.graph import graph as programmer_graph
    from agent.graphs.reviewer.graph import graph as reviewer_graph

    from packages.shared.src.types import (
        ManagerGraphState,
        PlannerGraphState,
        ProgrammerGraphState,
        ReviewerGraphState,
    )

    # Test rules
    test_rules = """
    1. All holes must have a minimum diameter of 5mm
    2. Wall thickness must be at least 3mm
    """.strip()

    print(f"\n📝 Input Rules:\n{test_rules}\n")

    # =========================================================================
    # STEP 1: MANAGER (Parse Rules)
    # =========================================================================

    print("\n" + "="*70)
    print("STEP 1: MANAGER AGENT")
    print("="*70)
    print("\nTask: Parse natural language rules into structured format")
    print("Graph: apps/agent/src/graphs/manager/")
    input("\nPress Enter to run Manager...")

    manager_state: ManagerGraphState = {
        "messages": [],
        "rules_text": test_rules,
        "rules": [],
        "error": None,
        "context_notes": [],
        "iteration_history": [],
        "request_type": "generate_code",
        "job_id": "debug_001",
    }

    # ADD BREAKPOINT HERE if you want to step through Manager
    # import pdb; pdb.set_trace()

    manager_result = await manager_graph.ainvoke(manager_state)

    print_state(manager_result, "MANAGER OUTPUT")

    if manager_result.get('rules'):
        print("\n📋 Parsed Rules:")
        for rule in manager_result['rules']:
            print(f"   - {rule.id}: {rule.content}")

    # =========================================================================
    # STEP 2: PLANNER (Create Plan)
    # =========================================================================

    print("\n" + "="*70)
    print("STEP 2: PLANNER AGENT")
    print("="*70)
    print("\nTask: Create code generation plan")
    print("Graph: apps/agent/src/graphs/planner/")
    input("\nPress Enter to run Planner...")

    planner_state: PlannerGraphState = {
        "messages": manager_result.get('messages', []),
        "rules_text": test_rules,
        "rules": manager_result.get('rules', []),
        "error": None,
        "context_notes": [],
        "iteration_history": [],
        "plan": None,
        "plan_approved": False,
        "plan_change_request": None,
    }

    # ADD BREAKPOINT HERE
    # import pdb; pdb.set_trace()

    planner_result = await planner_graph.ainvoke(planner_state)

    print_state(planner_result, "PLANNER OUTPUT")

    if planner_result.get('plan'):
        plan = planner_result['plan']
        print("\n📐 Detailed Plan:")
        print(f"   Strategy: {plan.strategy}")
        print(f"\n   Steps:")
        for i, step in enumerate(plan.steps, 1):
            print(f"      {i}. {step.description}")
        print(f"\n   NX Open APIs needed:")
        for api in plan.nx_open_apis[:5]:
            print(f"      - {api}")

    # =========================================================================
    # STEP 3: PROGRAMMER (Generate Code)
    # =========================================================================

    print("\n" + "="*70)
    print("STEP 3: PROGRAMMER AGENT")
    print("="*70)
    print("\nTask: Generate C# code using NX Open API")
    print("Graph: apps/agent/src/graphs/programmer/")
    print("Note: This agent has TOOLS and CONDITIONAL ROUTING!")
    input("\nPress Enter to run Programmer...")

    programmer_state: ProgrammerGraphState = {
        "messages": planner_result.get('messages', []),
        "rules_text": test_rules,
        "rules": planner_result.get('rules', []),
        "error": None,
        "context_notes": [],
        "iteration_history": [],
        "plan": planner_result['plan'],
        "generated_code": None,
        "iteration": 0,
        "max_iterations": 5,
        "needs_help": False,
        "help_request": None,
        "validation_errors": [],
    }

    # ADD BREAKPOINT HERE - Most interesting to debug!
    # import pdb; pdb.set_trace()

    print("\n⚙️  Programmer is running (this may take 30-60 seconds)...")
    print("   The agent will:")
    print("   - Generate C# code")
    print("   - Use tools (validate_code, search_nx_docs)")
    print("   - Retry if validation fails")
    print("   - Route dynamically based on results")

    programmer_result = await programmer_graph.ainvoke(programmer_state)

    print_state(programmer_result, "PROGRAMMER OUTPUT")

    if programmer_result.get('generated_code'):
        code = programmer_result['generated_code']
        print(f"\n💻 Generated C# Code Preview:")
        print("   " + "-"*66)
        lines = code.code.splitlines()
        for i, line in enumerate(lines[:20], 1):  # Show first 20 lines
            print(f"   {i:3d} | {line}")
        if len(lines) > 20:
            print(f"   ... ({len(lines) - 20} more lines)")
        print("   " + "-"*66)

    # =========================================================================
    # STEP 4: REVIEWER (Review Code)
    # =========================================================================

    print("\n" + "="*70)
    print("STEP 4: REVIEWER AGENT")
    print("="*70)
    print("\nTask: Review generated code for quality")
    print("Graph: apps/agent/src/graphs/reviewer/")
    print("Note: If issues found, would trigger feedback loop to Programmer!")
    input("\nPress Enter to run Reviewer...")

    reviewer_state: ReviewerGraphState = {
        "messages": programmer_result.get('messages', []),
        "rules_text": test_rules,
        "rules": programmer_result.get('rules', []),
        "error": None,
        "context_notes": [],
        "iteration_history": [],
        "generated_code": programmer_result['generated_code'],
        "review_feedback": None,
        "approved": False,
        "review_count": 0,
        "needs_revision": False,
    }

    # ADD BREAKPOINT HERE
    # import pdb; pdb.set_trace()

    reviewer_result = await reviewer_graph.ainvoke(reviewer_state)

    print_state(reviewer_result, "REVIEWER OUTPUT")

    if reviewer_result.get('review_feedback'):
        feedback = reviewer_result['review_feedback']
        print(f"\n📝 Review Details:")
        print(f"   Approved: {'✅ YES' if feedback.approved else '❌ NO'}")

        if feedback.issues:
            print(f"\n   Issues found ({len(feedback.issues)}):")
            for i, issue in enumerate(feedback.issues, 1):
                print(f"      {i}. {issue}")

        if feedback.suggestions:
            print(f"\n   Suggestions ({len(feedback.suggestions)}):")
            for i, suggestion in enumerate(feedback.suggestions, 1):
                print(f"      {i}. {suggestion}")

        if reviewer_result.get('needs_revision'):
            print(f"\n   🔄 Would trigger feedback loop back to Programmer!")
        else:
            print(f"\n   ✅ Code approved - workflow would END")

    # =========================================================================
    # SUMMARY
    # =========================================================================

    print("\n" + "="*70)
    print("✅ STEP-BY-STEP EXECUTION COMPLETED")
    print("="*70)
    print("\nYou've seen:")
    print("  ✓ Manager parse rules")
    print("  ✓ Planner create strategy")
    print("  ✓ Programmer generate code (with tools & routing)")
    print("  ✓ Reviewer evaluate quality")
    print("\nNext steps for debugging:")
    print("  1. Add breakpoints: import pdb; pdb.set_trace()")
    print("  2. Inspect individual nodes in each graph")
    print("  3. Run with debugger: python -m pdb debug_agent_step_by_step.py")
    print("  4. Check routing functions in programmer/graph.py")
    print("\n✨ Happy debugging!\n")


if __name__ == "__main__":
    asyncio.run(debug_step_by_step())
