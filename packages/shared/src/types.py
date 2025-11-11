"""Type definitions for NX Code Generator graphs."""

from typing import Annotated, Any, Literal, Optional, TypedDict
from langgraph.graph import add_messages
from langchain_core.messages import BaseMessage
from pydantic import BaseModel, Field


class ValidationRule(BaseModel):
    """A validation rule in natural language."""

    id: str = Field(description="Unique identifier for the rule")
    content: str = Field(description="Natural language description of the validation rule")
    category: Optional[str] = Field(
        default=None, description="Category of rule (e.g., geometry, dimensions, materials)"
    )


class PlanStep(BaseModel):
    """A single step in the code generation plan."""

    id: str = Field(description="Unique identifier for this step")
    description: str = Field(description="What needs to be done")
    completed: bool = Field(default=False, description="Whether this step is completed")
    outcome: Optional[str] = Field(default=None, description="Result of completing this step")


class CodeGenerationPlan(BaseModel):
    """Plan for generating C# validation code."""

    strategy: str = Field(description="High-level strategy for code generation")
    steps: list[PlanStep] = Field(description="Ordered steps to implement validation")
    nx_open_apis: list[str] = Field(
        description="Required NX Open API classes/methods to use"
    )
    validation_approach: str = Field(
        description="Approach for validating models (e.g., iterate features, check properties)"
    )


class GeneratedCode(BaseModel):
    """Generated C# NX Open validation code."""

    code: str = Field(description="Complete C# code with NX Open API calls")
    class_name: str = Field(description="Name of the main validation class")
    methods: list[str] = Field(description="List of method names in the generated code")
    dependencies: list[str] = Field(description="Required NX Open assemblies/namespaces")


class ReviewFeedback(BaseModel):
    """Feedback from code review."""

    approved: bool = Field(description="Whether the code is approved")
    issues: list[str] = Field(default_factory=list, description="List of issues found")
    suggestions: list[str] = Field(
        default_factory=list, description="Suggestions for improvement"
    )


class IterationRecord(BaseModel):
    """Record of a single iteration attempt."""

    iteration_number: int
    action: str = Field(description="What action was taken")
    result: str = Field(description="Outcome of the action")
    timestamp: str = Field(description="When this iteration occurred")


# Session tracking for cross-graph communication
class SessionInfo(BaseModel):
    """Information about a graph session."""

    session_id: str = Field(description="Unique session identifier")
    graph_type: str = Field(description="Type of graph (planner, programmer, reviewer)")
    status: str = Field(description="Session status (active, interrupted, completed, error)")
    created_at: str = Field(description="Session creation timestamp")
    last_updated: str = Field(description="Last update timestamp")


# Base graph state shared across all graphs
class GraphState(TypedDict):
    """Base state for all graphs."""

    messages: Annotated[list[BaseMessage], add_messages]
    rules_text: str
    rules: list[ValidationRule]
    error: Optional[str]
    context_notes: list[str]  # Agent's observations and reasoning
    iteration_history: list[IterationRecord]  # Track all attempts


class ManagerGraphState(GraphState):
    """Enhanced state for Manager graph with dynamic routing support."""

    request_type: Literal["generate_code", "update_rules", "status", "resume_session"]
    job_id: str

    # Workflow state tracking
    workflow_phase: Optional[str]  # planning, programming, reviewing, completed
    workflow_status: Optional[str]  # active, waiting, error, completed

    # Session management
    planner_session: Optional[SessionInfo]
    programmer_session: Optional[SessionInfo]
    reviewer_session: Optional[SessionInfo]

    # Cross-graph data
    plan: Optional[CodeGenerationPlan]
    generated_code: Optional[GeneratedCode]
    review_feedback: Optional[ReviewFeedback]

    # Routing flags
    needs_revision: bool
    needs_help: bool
    plan_approved: bool


class PlannerGraphState(GraphState):
    """State for Planner graph."""

    plan: Optional[CodeGenerationPlan]
    plan_approved: bool
    plan_change_request: Optional[str]  # Request to update the plan


class ProgrammerGraphState(GraphState):
    """State for Programmer graph."""

    plan: CodeGenerationPlan
    generated_code: Optional[GeneratedCode]
    review_feedback: Optional[ReviewFeedback]  # Feedback from code review
    iteration: int
    max_iterations: int
    needs_help: bool  # Whether agent requested human help
    help_request: Optional[str]  # Details of help request
    validation_errors: list[str]  # Syntax/compilation errors found
    needs_revision: bool  # Whether code should be revised based on review


class ReviewerGraphState(GraphState):
    """State for Reviewer graph."""

    generated_code: GeneratedCode
    review_feedback: Optional[ReviewFeedback]
    approved: bool
    review_count: int  # Track number of review iterations
    needs_revision: bool  # Whether code should go back to programmer
