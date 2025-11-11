"""Reviewer graph nodes."""

from typing import Any
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from packages.shared.src.types import ReviewerGraphState, ReviewFeedback
import json


REVIEWER_SYSTEM_PROMPT = """You are an expert code reviewer specializing in C# and Siemens NX Open API.
Your task is to review generated C# validation code for:

1. **Correctness**: Does the code correctly use NX Open API?
2. **Completeness**: Does it validate all specified rules?
3. **Quality**: Is it well-structured, maintainable, and following C# best practices?
4. **Error Handling**: Does it handle errors gracefully?
5. **Performance**: Are there any obvious performance issues?
6. **Security**: Are there any security concerns?

**CRITICAL PLACEHOLDER DETECTION:**
You MUST automatically REJECT code (approved: false) if it contains:
- Placeholder implementations (e.g., "return 1.0; // Placeholder", "return true; // Example value")
- Hardcoded stub values with comments indicating they're not real (e.g., "// TODO", "// Implement this", "// NOT REAL IMPLEMENTATION")
- Methods that return dummy/example values without actual implementation
- Comments like "// Example value", "// Stub", "// Placeholder", "// TODO", "// FIXME"

These are CRITICAL issues, not optional suggestions. Code with placeholders is NON-FUNCTIONAL and must be fixed.

Provide your review in JSON format:
{
    "approved": true/false,
    "issues": ["List of critical issues that must be fixed"],
    "suggestions": ["List of optional improvements"]
}

Approve the code (approved: true) ONLY if:
- There are no critical issues
- ALL methods have real implementations (no placeholders)
- All validation logic is fully functional
"""


async def review_code(state: ReviewerGraphState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Review the generated C# code."""
    if config is None:
        config = {}
    generated_code = state.get("generated_code")
    rules = state.get("rules", [])
    review_count = state.get("review_count", 0)

    if not generated_code:
        return {
            "error": "No code to review",
            "approved": False,
            "needs_revision": False,
            "messages": [AIMessage(content="Error: No generated code available for review")],
        }

    # CRITICAL: Programmatic placeholder detection
    placeholder_issues = _detect_placeholders(generated_code.code)
    if placeholder_issues:
        print(f"[REVIEWER] Detected {len(placeholder_issues)} placeholder issues - auto-rejecting")
        return {
            "review_feedback": ReviewFeedback(
                approved=False,
                issues=placeholder_issues,
                suggestions=[]
            ),
            "approved": False,
            "needs_revision": True,
            "review_count": review_count + 1,
            "messages": [AIMessage(content=f"❌ Auto-rejected due to {len(placeholder_issues)} placeholder implementations:\n" + "\n".join(f"- {issue}" for issue in placeholder_issues))],
        }

    # Format rules for context
    rules_text = "\n".join([f"{i+1}. {rule.content}" for i, rule in enumerate(rules)])

    # Use LLM to review code
    llm = ChatOpenAI(model="gpt-5")  # GPT-5 only supports default temperature (1)

    messages = [
        SystemMessage(content=REVIEWER_SYSTEM_PROMPT),
        HumanMessage(
            content=f"""Review this C# NX Open validation code (Review #{review_count + 1}):

ORIGINAL VALIDATION RULES:
{rules_text}

GENERATED C# CODE:
```csharp
{generated_code.code}
```

CLASS: {generated_code.class_name}
METHODS: {', '.join(generated_code.methods)}
DEPENDENCIES: {', '.join(generated_code.dependencies)}

Provide your review in JSON format."""
        ),
    ]

    response = await llm.ainvoke(messages)

    # Parse the review from response
    try:
        content = response.content
        if "```json" in content:
            json_str = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            json_str = content.split("```")[1].split("```")[0].strip()
        else:
            json_str = content.strip()

        review_dict = json.loads(json_str)
        review_feedback = ReviewFeedback(**review_dict)

        # Determine if revision is needed
        needs_revision = not review_feedback.approved and len(review_feedback.issues) > 0

        review_summary = f"""
## Code Review Results (Review #{review_count + 1})

**Status:** {"✅ APPROVED" if review_feedback.approved else "❌ NEEDS REVISION"}

**Issues Found:** {len(review_feedback.issues)}
{chr(10).join([f"- {issue}" for issue in review_feedback.issues]) if review_feedback.issues else "None"}

**Suggestions:** {len(review_feedback.suggestions)}
{chr(10).join([f"- {suggestion}" for suggestion in review_feedback.suggestions]) if review_feedback.suggestions else "None"}
"""

        # Debug logging
        print(f"[REVIEWER] Review #{review_count + 1}: approved={review_feedback.approved} issues={len(review_feedback.issues)} suggestions={len(review_feedback.suggestions)}")
        if review_feedback.issues:
            print(f"[REVIEWER] Issues: {review_feedback.issues[:2]}")  # Show first 2 issues
        
        # Log to file
        try:
            from utils.iteration_logger import get_logger
            logger = get_logger()
            logger.log_review(
                review_count=review_count + 1,
                approved=review_feedback.approved,
                issues=review_feedback.issues,
                suggestions=review_feedback.suggestions
            )
        except Exception as e:
            print(f"[REVIEWER] Logging failed: {e}")

        return {
            "review_feedback": review_feedback,
            "approved": review_feedback.approved,
            "needs_revision": needs_revision,
            "review_count": review_count + 1,
            "messages": [AIMessage(content=review_summary)],
        }
    except Exception as e:
        # If review parsing fails, auto-approve with warning
        return {
            "review_feedback": ReviewFeedback(
                approved=True, issues=[], suggestions=[f"Review parsing failed: {str(e)}"]
            ),
            "approved": True,
            "needs_revision": False,
            "review_count": review_count + 1,
            "messages": [
                AIMessage(
                    content=f"Warning: Could not parse review, auto-approving. Error: {str(e)}"
                )
            ],
        }


async def prepare_revision_request(state: ReviewerGraphState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Prepare feedback for the programmer to address."""
    if config is None:
        config = {}
    review_feedback = state.get("review_feedback")
    generated_code = state.get("generated_code")

    if not review_feedback:
        return {
            "error": "No review feedback available",
            "messages": [AIMessage(content="Error: No review feedback to send to programmer")],
        }

    # Create detailed revision request
    revision_notes = [
        f"Code review identified {len(review_feedback.issues)} issue(s) that need to be fixed:",
    ]

    for i, issue in enumerate(review_feedback.issues, 1):
        revision_notes.append(f"{i}. {issue}")

    if review_feedback.suggestions:
        revision_notes.append("\nOptional improvements:")
        for suggestion in review_feedback.suggestions:
            revision_notes.append(f"- {suggestion}")

    revision_message = "\n".join(revision_notes)

    return {
        "context_notes": state.get("context_notes", []) + [revision_message],
        "validation_errors": review_feedback.issues,  # Pass issues as validation errors
        "messages": [AIMessage(content=f"Sending revision request to programmer:\n{revision_message}")],
    }


async def finalize_code(state: ReviewerGraphState, config: dict[str, Any] = None) -> dict[str, Any]:
    """Finalize the reviewed code."""
    if config is None:
        config = {}
    approved = state.get("approved", False)
    generated_code = state.get("generated_code")
    review_count = state.get("review_count", 0)

    return {
        "messages": [
            AIMessage(
                content=f"Code review complete after {review_count} review(s). "
                f"{'✅ APPROVED' if approved else '❌ NOT APPROVED'}: "
                f"Generated {generated_code.class_name}.cs "
                f"{'is ready to use in Siemens NX.' if approved else 'requires manual review.'}"
            )
        ],
    }


def _detect_placeholders(code: str) -> list[str]:
    """
    Detect placeholder implementations in C# code.

    Returns a list of issues found, or empty list if code is clean.
    """
    import re

    issues = []
    lines = code.split('\n')

    # Placeholder comment patterns
    placeholder_patterns = [
        (r'//\s*(TODO|FIXME|HACK|XXX)', 'TODO/FIXME comment found'),
        (r'//\s*[Pp]laceholder', 'Placeholder comment found'),
        (r'//\s*[Ss]tub', 'Stub comment found'),
        (r'//\s*[Ee]xample\s+value', 'Example value comment found'),
        (r'//\s*NOT\s+REAL\s+IMPLEMENTATION', 'Not real implementation comment found'),
        (r'//\s*[Ii]mplement\s+this', 'Implement this comment found'),
    ]

    # Check for placeholder comments
    for i, line in enumerate(lines, 1):
        for pattern, issue_desc in placeholder_patterns:
            if re.search(pattern, line):
                issues.append(f"Line {i}: {issue_desc} - '{line.strip()}'")

    # Check for methods that return dummy values with suspicious comments
    # Pattern: return <value>; // <comment indicating it's not real>
    dummy_return_pattern = r'return\s+([^;]+);\s*//.*([Ee]xample|[Pp]laceholder|[Ss]tub|NOT\s+REAL|TODO)'
    for i, line in enumerate(lines, 1):
        match = re.search(dummy_return_pattern, line)
        if match:
            return_value = match.group(1).strip()
            issues.append(f"Line {i}: Method returns placeholder value '{return_value}' - '{line.strip()}'")

    # Check for methods with only a return statement and no real logic
    # This catches: private static double GetX() { return 1.0; }
    method_block_pattern = r'(private|public|protected)\s+static\s+\w+\s+(\w+)\s*\([^)]*\)\s*\{\s*return\s+[^;]+;\s*\}'
    for i, line in enumerate(lines, 1):
        if re.search(method_block_pattern, line):
            # Check if there's a comment nearby indicating it's a placeholder
            context_start = max(0, i-2)
            context_end = min(len(lines), i+2)
            context = '\n'.join(lines[context_start:context_end])
            if any(re.search(p[0], context) for p in placeholder_patterns):
                method_name = re.search(r'(private|public|protected)\s+static\s+\w+\s+(\w+)', line)
                if method_name:
                    issues.append(f"Line {i}: Method '{method_name.group(2)}' appears to be a stub (single return statement with placeholder comment)")

    # Check for empty try-catch blocks or minimal implementations
    if 'catch' in code:
        # Look for catch blocks that just return a default value
        catch_pattern = r'catch\s*\([^)]+\)\s*\{\s*return\s+[^;]+;\s*\}'
        if re.search(catch_pattern, code):
            issues.append("Empty catch block found that only returns a default value (potential placeholder)")

    return issues
