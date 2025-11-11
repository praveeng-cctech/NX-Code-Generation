#!/usr/bin/env python3
"""
Standalone test script to run and debug the agent system WITHOUT API/UI.

This script allows you to:
1. Run the agent system in isolation
2. Add breakpoints for debugging
3. See detailed output at each step
4. Test with custom validation rules
"""

import sys
import os
from pathlib import Path
import asyncio

# Add project paths (same as run.py)
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "apps" / "agent" / "src"))
sys.path.insert(0, str(project_root / "apps" / "api" / "src"))
sys.path.insert(0, str(project_root / "packages" / "shared" / "src"))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Check for OpenAI API key
if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "your_openai_api_key_here":
    print("❌ ERROR: Please set your OPENAI_API_KEY in the .env file")
    sys.exit(1)

print("✅ Environment configured")

# Import the supervisor graph
from agent.graphs.supervisor.graph import graph as supervisor_graph, SupervisorState


async def test_agent_standalone():
    """Run the agent system standalone with test data."""

    print("\n" + "="*70)
    print("🤖 TESTING AGENT SYSTEM STANDALONE")
    print("="*70 + "\n")

    # Test validation rules (customize these!)
    test_rules = """
    1. All holes must have a minimum diameter of 5mm
    2. Wall thickness must be at least 3mm
    3. All parts must have a material assigned
    """.strip()

    print("📝 Input Rules:")
    print(test_rules)
    print("\n" + "-"*70 + "\n")

    # Create initial state
    initial_state: SupervisorState = {
        "messages": [],
        "rules_text": test_rules,
        "rules": [],
        "error": None,
        "context_notes": [],
        "iteration_history": [],
        "job_id": "test_001",
        "request_type": "generate_code",
        "stage": "manager",  # Start with manager
        "programmer_revision_count": 0,
    }

    print("🚀 Running agent system...")
    print("   Stage flow: Manager → Planner → Programmer → Reviewer")
    print("   (With potential feedback loops)\n")

    # Run the supervisor graph
    # Add breakpoint here: import pdb; pdb.set_trace()
    result = await supervisor_graph.ainvoke(initial_state)

    print("\n" + "="*70)
    print("✅ AGENT EXECUTION COMPLETED")
    print("="*70 + "\n")

    # Print results
    print("📊 EXECUTION SUMMARY:")
    print("-"*70)

    # Check for errors
    if result.get("error"):
        print(f"❌ Error: {result['error']}\n")
        return

    # Show parsed rules
    print(f"\n📋 Parsed Rules: {len(result.get('rules', []))} rules")
    for i, rule in enumerate(result.get('rules', []), 1):
        print(f"   {i}. {rule.content}")

    # Show plan
    plan = result.get('plan')
    if plan:
        print(f"\n📐 Generation Plan:")
        print(f"   Strategy: {plan.strategy}")
        print(f"   Steps: {len(plan.steps)}")
        for i, step in enumerate(plan.steps, 1):
            status = "✓" if step.completed else "○"
            print(f"   {status} {i}. {step.description}")
        print(f"   NX APIs: {', '.join(plan.nx_open_apis[:3])}...")

    # Show generated code
    generated_code = result.get('generated_code')
    if generated_code:
        print(f"\n💻 Generated Code:")
        print(f"   Class: {generated_code.class_name}")
        print(f"   Methods: {', '.join(generated_code.methods)}")
        print(f"   Lines: {len(generated_code.code.splitlines())}")
        print(f"   Dependencies: {', '.join(generated_code.dependencies)}")

    # Show review feedback
    review_feedback = result.get('review_feedback')
    if review_feedback:
        print(f"\n📝 Review Feedback:")
        print(f"   Approved: {'✅' if review_feedback.approved else '❌'}")
        if review_feedback.issues:
            print(f"   Issues: {len(review_feedback.issues)}")
            for issue in review_feedback.issues[:3]:
                print(f"      - {issue}")
        if review_feedback.suggestions:
            print(f"   Suggestions: {len(review_feedback.suggestions)}")

    # Show feedback loop metrics
    revision_count = result.get('programmer_revision_count', 0)
    print(f"\n🔄 Feedback Loops:")
    print(f"   Programmer ↔ Reviewer iterations: {revision_count}")

    # Show iteration history
    iteration_history = result.get('iteration_history', [])
    if iteration_history:
        print(f"\n📜 Iteration History: {len(iteration_history)} iterations")
        for record in iteration_history[:5]:  # Show first 5
            print(f"   #{record.iteration_number}: {record.action}")
            print(f"      Result: {record.result[:60]}...")

    # Show final stage
    print(f"\n🏁 Final Stage: {result.get('stage', 'unknown')}")

    # Show the actual generated code
    if generated_code:
        print("\n" + "="*70)
        print("📄 GENERATED C# CODE")
        print("="*70)
        print(generated_code.code)
        print("="*70)

    print("\n✨ Test completed successfully!\n")


async def test_individual_graph():
    """Test individual graphs in isolation (for detailed debugging)."""

    print("\n" + "="*70)
    print("🔬 TESTING INDIVIDUAL GRAPH")
    print("="*70 + "\n")

    # Example: Test Manager graph only
    from agent.graphs.manager.graph import graph as manager_graph
    from packages.shared.src.types import ManagerGraphState

    test_rules = "All holes must have minimum diameter of 5mm"

    manager_state: ManagerGraphState = {
        "messages": [],
        "rules_text": test_rules,
        "rules": [],
        "error": None,
        "context_notes": [],
        "iteration_history": [],
        "request_type": "generate_code",
        "job_id": "test_manager",
    }

    print("Testing Manager graph only...")
    result = await manager_graph.ainvoke(manager_state)

    print(f"\n✅ Manager parsed {len(result.get('rules', []))} rules:")
    for rule in result.get('rules', []):
        print(f"   - ID: {rule.id}")
        print(f"     Content: {rule.content}")
        print(f"     Category: {rule.category}")

    print("\n✨ Individual graph test completed!\n")


def main():
    """Main entry point with menu."""

    print("\n" + "="*70)
    print("🧪 NX CODE GENERATOR - STANDALONE AGENT TESTING")
    print("="*70)
    print("\nOptions:")
    print("  1. Run full agent system (Supervisor → all agents)")
    print("  2. Test individual graph (Manager only)")
    print("  3. Exit")
    print("\nFor debugging:")
    print("  - Add breakpoints in the code: import pdb; pdb.set_trace()")
    print("  - Run with: python -m pdb test_agent_standalone.py")
    print("  - Or use your IDE's debugger")

    choice = input("\nEnter choice (1-3): ").strip()

    if choice == "1":
        asyncio.run(test_agent_standalone())
    elif choice == "2":
        asyncio.run(test_individual_graph())
    elif choice == "3":
        print("Goodbye!")
    else:
        print("Invalid choice")


if __name__ == "__main__":
    main()
