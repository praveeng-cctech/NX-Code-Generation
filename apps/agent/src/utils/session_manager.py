"""Session management utilities for cross-graph communication."""

from typing import Any, Dict, Optional
from packages.shared.src.types import SessionInfo, ManagerGraphState
from datetime import datetime
import uuid


class SessionManager:
    """Manages sessions across different graphs."""

    def __init__(self):
        self._sessions: Dict[str, Dict[str, Any]] = {}

    def create_session(self, graph_type: str, initial_state: Dict[str, Any]) -> SessionInfo:
        """Create a new session for a specific graph type."""
        session_id = str(uuid.uuid4())

        session_info = SessionInfo(
            session_id=session_id,
            graph_type=graph_type,
            status="active",
            created_at=datetime.now().isoformat(),
            last_updated=datetime.now().isoformat()
        )

        self._sessions[session_id] = {
            "info": session_info,
            "state": initial_state,
            "history": []
        }

        return session_info

    def update_session(self, session_id: str, updates: Dict[str, Any]) -> bool:
        """Update session state."""
        if session_id not in self._sessions:
            return False

        self._sessions[session_id]["state"].update(updates)
        self._sessions[session_id]["info"].last_updated = datetime.now().isoformat()

        # Track update in history
        self._sessions[session_id]["history"].append({
            "timestamp": datetime.now().isoformat(),
            "updates": list(updates.keys())
        })

        return True

    def get_session_state(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get current session state."""
        if session_id not in self._sessions:
            return None
        return self._sessions[session_id]["state"]

    def get_session_info(self, session_id: str) -> Optional[SessionInfo]:
        """Get session information."""
        if session_id not in self._sessions:
            return None
        return self._sessions[session_id]["info"]

    def close_session(self, session_id: str) -> bool:
        """Close a session."""
        if session_id not in self._sessions:
            return False

        self._sessions[session_id]["info"].status = "completed"
        self._sessions[session_id]["info"].last_updated = datetime.now().isoformat()
        return True

    def list_active_sessions(self, graph_type: Optional[str] = None) -> list[SessionInfo]:
        """List all active sessions, optionally filtered by graph type."""
        active_sessions = []
        for session_data in self._sessions.values():
            info = session_data["info"]
            if info.status == "active":
                if graph_type is None or info.graph_type == graph_type:
                    active_sessions.append(info)
        return active_sessions


# Global session manager instance
session_manager = SessionManager()


def create_planner_session(state: ManagerGraphState) -> SessionInfo:
    """Create a planner session with current state."""
    planner_state = {
        "rules": state.get("rules", []),
        "rules_text": state.get("rules_text", ""),
        "messages": state.get("messages", []),
        "context_notes": state.get("context_notes", []),
    }

    return session_manager.create_session("planner", planner_state)


def create_programmer_session(state: ManagerGraphState) -> SessionInfo:
    """Create a programmer session with current state."""
    programmer_state = {
        "plan": state.get("plan"),
        "rules": state.get("rules", []),
        "messages": state.get("messages", []),
        "context_notes": state.get("context_notes", []),
        "iteration": 0,
        "max_iterations": 5,
        "needs_help": False,
        "validation_errors": state.get("validation_errors", []),
    }

    # Add revision context if this is a restart
    if state.get("review_feedback") and not state.get("review_feedback").approved:
        programmer_state["review_feedback"] = state["review_feedback"]
        programmer_state["generated_code"] = state.get("generated_code")

    return session_manager.create_session("programmer", programmer_state)


def create_reviewer_session(state: ManagerGraphState) -> SessionInfo:
    """Create a reviewer session with current state."""
    reviewer_state = {
        "generated_code": state.get("generated_code"),
        "rules": state.get("rules", []),
        "messages": state.get("messages", []),
        "review_count": 0,
        "approved": False,
        "needs_revision": False,
    }

    return session_manager.create_session("reviewer", reviewer_state)


def simulate_graph_execution(session_id: str, graph_type: str) -> Dict[str, Any]:
    """
    Simulate graph execution for the POC.
    In a real implementation, this would trigger actual graph execution.
    """
    session_state = session_manager.get_session_state(session_id)
    if not session_state:
        return {"error": f"Session {session_id} not found"}

    # Simulate processing based on graph type
    if graph_type == "planner":
        # Simulate planner creating a plan
        from packages.shared.src.types import CodeGenerationPlan, PlanStep

        plan = CodeGenerationPlan(
            strategy="Implement NX Open API validation using feature iteration",
            steps=[
                PlanStep(
                    id=str(uuid.uuid4()),
                    description="Initialize NX session and get part document",
                    completed=False
                ),
                PlanStep(
                    id=str(uuid.uuid4()),
                    description="Iterate through all features and validate rules",
                    completed=False
                ),
                PlanStep(
                    id=str(uuid.uuid4()),
                    description="Generate validation report",
                    completed=False
                )
            ],
            nx_open_apis=["Session", "Part", "Features", "Body"],
            validation_approach="Feature-based validation with rule checking"
        )

        result = {"plan": plan, "plan_approved": True}

    elif graph_type == "programmer":
        # Simulate programmer generating code
        from packages.shared.src.types import GeneratedCode

        code = '''using System;
using NXOpen;
using NXOpen.Features;

public class NXValidator
{
    public ValidationResult ValidateRules(Part part)
    {
        var results = new List<string>();

        foreach (Feature feature in part.Features)
        {
            // Validate feature against rules
            results.Add($"Feature {feature.Name} validated");
        }

        return new ValidationResult(results);
    }
}'''

        generated_code = GeneratedCode(
            code=code,
            class_name="NXValidator",
            methods=["ValidateRules"],
            dependencies=["NXOpen", "NXOpen.Features"]
        )

        result = {"generated_code": generated_code}

    elif graph_type == "reviewer":
        # Simulate reviewer reviewing code
        from packages.shared.src.types import ReviewFeedback

        review_feedback = ReviewFeedback(
            approved=True,
            issues=[],
            suggestions=["Consider adding error handling for null features"]
        )

        result = {"review_feedback": review_feedback, "approved": True, "needs_revision": False}

    else:
        result = {"error": f"Unknown graph type: {graph_type}"}

    # Update session with results
    session_manager.update_session(session_id, result)

    return result