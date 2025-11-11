# NX Code Generator - Architecture Documentation

**Version:** 0.1.0
**Last Updated:** 2025-01-09
**Author:** System Architecture Documentation

---

## Table of Contents

1. [System Overview](#system-overview)
2. [High-Level Architecture](#high-level-architecture)
3. [Component Architecture](#component-architecture)
4. [Database Structure](#database-structure)
5. [API Specification](#api-specification)
6. [Agent Architecture](#agent-architecture)
7. [Frontend Architecture](#frontend-architecture)
8. [External Dependencies](#external-dependencies)
9. [Deployment Architecture](#deployment-architecture)
10. [Technology Stack](#technology-stack)

---

## 1. System Overview

NX Code Generator is an **agentic AI system** that transforms natural language validation rules into production-ready C# NX Open API code. The system uses a **multi-agent architecture** built on LangGraph, where specialized agents collaborate to analyze, plan, generate, and review code.

### Key Features

- 🤖 **True Agentic Behavior** - Autonomous decision-making with feedback loops
- 🔄 **Multi-Agent Coordination** - Supervisor orchestrates 4 specialized agents
- 🛠️ **Tool Autonomy** - Agents choose and use tools as needed
- ✅ **Quality Assurance** - Built-in code review and validation
- 🌐 **Web Interface** - Modern drag-and-drop UI for easy interaction
- 📊 **Real-time Status** - Live progress tracking and job management

### Use Case

**Input:**
```text
All holes must have minimum diameter of 5mm
Wall thickness must be at least 3mm
```

**Output:**
```csharp
using System;
using NXOpen;
using NXOpen.Features;

public class NXValidator
{
    public ValidationResult ValidateHoleDiameter(Part part)
    {
        // Complete C# code with NX Open API calls
    }
}
```

---

## 2. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Web UI (HTML/CSS/JS) - http://localhost:8000           │  │
│  │  - File Upload (drag & drop)                             │  │
│  │  - Text Input                                             │  │
│  │  - Real-time Status Polling                              │  │
│  │  - Code Preview & Download                               │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────────┘
                         │ HTTP/REST
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                       FASTAPI SERVER                            │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  REST API (Python FastAPI)                               │  │
│  │  - POST /generate                                         │  │
│  │  - POST /upload                                           │  │
│  │  - GET /status/{job_id}                                   │  │
│  │  - GET /code/{job_id}                                     │  │
│  │  - GET /jobs                                              │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Background Task Queue                                    │  │
│  │  - Async job processing                                   │  │
│  │  - Job status tracking                                    │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────────┘
                         │ In-process call
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    LANGGRAPH SUPERVISOR                         │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Supervisor Agent (Coordinator)                          │  │
│  │  - Dynamic routing based on state                        │  │
│  │  - Manages agent lifecycle                               │  │
│  │  - Handles feedback loops                                │  │
│  │  - Enforces iteration limits                             │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌───────────┐  ┌──────────┐  ┌────────────┐  ┌──────────┐   │
│  │  Manager  │→ │ Planner  │→ │ Programmer │⇄ │ Reviewer │   │
│  │   Agent   │  │  Agent   │  │   Agent    │  │  Agent   │   │
│  └───────────┘  └──────────┘  └────────────┘  └──────────┘   │
│       │              │              │     ▲          │          │
│       │              │              │     │          │          │
│       │              │              │     └──────────┘          │
│       │              │              │   Feedback Loop           │
│       └──────────────┴──────────────┴───────────────┘          │
│                      Shared State                               │
└────────────────────────┬────────────────────────────────────────┘
                         │ API calls
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   EXTERNAL SERVICES                             │
│  ┌──────────────────┐  ┌─────────────────┐  ┌───────────────┐ │
│  │  OpenAI API      │  │  LangSmith      │  │  NX Docs      │ │
│  │  - GPT-4o model  │  │  - Tracing      │  │  - API refs   │ │
│  │  - Chat/Tools    │  │  - Debugging    │  │  - Examples   │ │
│  └──────────────────┘  └─────────────────┘  └───────────────┘ │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                     DATA PERSISTENCE                            │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Current: In-Memory Dict                                  │  │
│  │  - Job storage (temporary)                                │  │
│  │  - Session state                                          │  │
│  │                                                            │  │
│  │  Proposed: PostgreSQL/MongoDB                             │  │
│  │  - Jobs table                                             │  │
│  │  - Generated code table                                   │  │
│  │  - Iteration history                                      │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Component Architecture

### 3.1 Frontend Layer (Web UI)

**Technology:** Vanilla JavaScript, HTML5, CSS3
**Location:** `apps/ui/`

```
┌──────────────────────────────────────────────────────┐
│              Web UI Components                       │
├──────────────────────────────────────────────────────┤
│                                                      │
│  📤 Input Section                                    │
│  ├─ File Upload (drag & drop)                       │
│  ├─ Text Area (manual entry)                        │
│  └─ Tab Switcher                                     │
│                                                      │
│  ⚙️ Status Section                                   │
│  ├─ Job ID display                                   │
│  ├─ Progress bar                                     │
│  ├─ Status indicator (pending/processing/completed) │
│  └─ Real-time polling (2s intervals)                │
│                                                      │
│  ✅ Results Section                                  │
│  ├─ Code preview (syntax highlighted)               │
│  ├─ Metadata (class name, methods, line count)      │
│  ├─ Copy to clipboard button                        │
│  └─ Download .cs file button                        │
│                                                      │
│  📋 Jobs History                                     │
│  ├─ Recent job list (last 10)                       │
│  ├─ Job status badges                               │
│  └─ Click to reload job                             │
│                                                      │
│  ❌ Error Section                                    │
│  ├─ Error message display                           │
│  └─ Retry button                                     │
│                                                      │
└──────────────────────────────────────────────────────┘
```

**Key Files:**
- `apps/ui/templates/index.html` - Main UI structure
- `apps/ui/static/js/app.js` - Client-side logic
- `apps/ui/static/css/styles.css` - Styling

### 3.2 API Layer (FastAPI)

**Technology:** Python 3.11+, FastAPI, Uvicorn
**Location:** `apps/api/src/main.py`

```
┌──────────────────────────────────────────────────────┐
│            FastAPI Application                       │
├──────────────────────────────────────────────────────┤
│                                                      │
│  Endpoints:                                          │
│  ┌────────────────────────────────────────────────┐ │
│  │ GET  /                                         │ │
│  │      → Serve Web UI (HTML)                     │ │
│  │                                                │ │
│  │ POST /generate                                 │ │
│  │      → Generate code from text                 │ │
│  │      Body: { rules_text: str }                 │ │
│  │      Returns: { job_id, status, created_at }   │ │
│  │                                                │ │
│  │ POST /upload                                   │ │
│  │      → Upload .txt/.md file                    │ │
│  │      Form-data: file                           │ │
│  │      Returns: { job_id, status, created_at }   │ │
│  │                                                │ │
│  │ GET  /status/{job_id}                          │ │
│  │      → Get job status                          │ │
│  │      Returns: JobStatus model                  │ │
│  │                                                │ │
│  │ GET  /code/{job_id}                            │ │
│  │      → Download generated .cs file             │ │
│  │      Returns: File (text/plain)                │ │
│  │                                                │ │
│  │ GET  /jobs                                     │ │
│  │      → List all jobs                           │ │
│  │      Returns: { total, jobs[] }                │ │
│  └────────────────────────────────────────────────┘ │
│                                                      │
│  Background Processing:                              │
│  ┌────────────────────────────────────────────────┐ │
│  │ BackgroundTasks                                │ │
│  │ └─ run_code_generation(job_id, rules_text)    │ │
│  │    • Updates job status                        │ │
│  │    • Invokes supervisor graph                  │ │
│  │    • Stores results                            │ │
│  │    • Handles errors                            │ │
│  └────────────────────────────────────────────────┘ │
│                                                      │
│  Middleware:                                         │
│  • CORS (allow all origins)                         │
│  • Static file serving                              │
│  • Jinja2 templates                                 │
│                                                      │
└──────────────────────────────────────────────────────┘
```

### 3.3 Agent Layer (LangGraph)

**Technology:** LangGraph, LangChain, OpenAI
**Location:** `apps/agent/src/graphs/`

#### Supervisor Graph

```
┌──────────────────────────────────────────────────────┐
│         Supervisor (Coordinator Agent)               │
├──────────────────────────────────────────────────────┤
│                                                      │
│  State: SupervisorState                              │
│  ├─ stage: str (manager/planner/programmer/...)     │
│  ├─ programmer_revision_count: int                  │
│  ├─ job_id: str                                      │
│  └─ ... (inherits GraphState)                       │
│                                                      │
│  Routing Logic:                                      │
│  ┌────────────────────────────────────────────────┐ │
│  │ route_supervisor(state) → next_agent           │ │
│  │                                                │ │
│  │ if stage == "manager" → run_manager           │ │
│  │ if stage == "planner" → run_planner           │ │
│  │ if stage == "programmer" → run_programmer     │ │
│  │ if stage == "reviewer" → run_reviewer         │ │
│  │ if stage == "done" → END                       │ │
│  └────────────────────────────────────────────────┘ │
│                                                      │
│  Feedback Loop Handling:                             │
│  • Reviewer sets needs_revision = True               │
│  • Supervisor routes back to Programmer              │
│  • Increments programmer_revision_count              │
│  • Max revisions enforced (5)                        │
│                                                      │
└──────────────────────────────────────────────────────┘
```

#### Manager Agent

```
┌──────────────────────────────────────────────────────┐
│              Manager Agent                           │
├──────────────────────────────────────────────────────┤
│  Purpose: Parse validation rules from text           │
│                                                      │
│  Input:  ManagerGraphState                           │
│  ├─ rules_text: str                                  │
│  └─ request_type: str                                │
│                                                      │
│  Processing:                                         │
│  1. Parse natural language rules                     │
│  2. Classify rule categories                         │
│  3. Create ValidationRule objects                    │
│  4. Validate rule completeness                       │
│                                                      │
│  Output: ManagerGraphState                           │
│  ├─ rules: list[ValidationRule]                      │
│  │   ├─ id: str                                      │
│  │   ├─ content: str                                 │
│  │   └─ category: str                                │
│  └─ stage: "planner"                                 │
│                                                      │
│  Routing: Linear (no conditional edges)              │
│                                                      │
└──────────────────────────────────────────────────────┘
```

#### Planner Agent

```
┌──────────────────────────────────────────────────────┐
│              Planner Agent                           │
├──────────────────────────────────────────────────────┤
│  Purpose: Create code generation strategy            │
│                                                      │
│  Input:  PlannerGraphState                           │
│  ├─ rules: list[ValidationRule]                      │
│  └─ rules_text: str                                  │
│                                                      │
│  Processing:                                         │
│  1. Analyze validation requirements                  │
│  2. Identify required NX Open APIs                   │
│  3. Create step-by-step plan                         │
│  4. Define validation approach                       │
│                                                      │
│  Output: PlannerGraphState                           │
│  ├─ plan: CodeGenerationPlan                         │
│  │   ├─ strategy: str                                │
│  │   ├─ steps: list[PlanStep]                        │
│  │   │   ├─ id: str                                  │
│  │   │   ├─ description: str                         │
│  │   │   ├─ completed: bool                          │
│  │   │   └─ outcome: str | null                      │
│  │   ├─ nx_open_apis: list[str]                      │
│  │   └─ validation_approach: str                     │
│  ├─ plan_approved: bool = True                       │
│  └─ stage: "programmer"                              │
│                                                      │
│  Routing: Linear (future: conditional for updates)   │
│                                                      │
└──────────────────────────────────────────────────────┘
```

#### Programmer Agent (AGENTIC)

```
┌──────────────────────────────────────────────────────────────┐
│              Programmer Agent (Agentic)                      │
├──────────────────────────────────────────────────────────────┤
│  Purpose: Generate C# NX Open validation code                │
│                                                              │
│  Input:  ProgrammerGraphState                                │
│  ├─ plan: CodeGenerationPlan                                 │
│  ├─ rules: list[ValidationRule]                              │
│  ├─ iteration: int                                           │
│  └─ max_iterations: int = 5                                  │
│                                                              │
│  Nodes & Routing:                                            │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  generate_action                                       │ │
│  │  • LLM with tool autonomy                             │ │
│  │  • Generates code OR calls tools                      │ │
│  │  ↓                                                     │ │
│  │  route_after_generate()                               │ │
│  │  ├─ has tool_calls? → handle_tool_response           │ │
│  │  ├─ has code? → extract_code                         │ │
│  │  └─ has error? → diagnose_error                      │ │
│  │                                                        │ │
│  │  handle_tool_response                                 │ │
│  │  • Executes tool calls                                │ │
│  │  • Processes results                                  │ │
│  │  • Updates state                                      │ │
│  │  ↓                                                     │ │
│  │  route_after_tool_response()                          │ │
│  │  ├─ needs_help? → request_help_interrupt             │ │
│  │  ├─ code ready? → extract_code                       │ │
│  │  └─ continue? → generate_action (LOOP!)              │ │
│  │                                                        │ │
│  │  extract_code                                          │ │
│  │  • Parse C# from messages                             │ │
│  │  • Extract class name, methods                        │ │
│  │  • Create GeneratedCode object                        │ │
│  │  ↓                                                     │ │
│  │  route_after_extract()                                │ │
│  │  ├─ has errors? → diagnose_error                     │ │
│  │  └─ success? → check_iteration_limit                 │ │
│  │                                                        │ │
│  │  check_iteration_limit                                │ │
│  │  • Check if max_iterations reached                    │ │
│  │  ↓                                                     │ │
│  │  route_after_iteration_check()                        │ │
│  │  ├─ max reached? → END                                │ │
│  │  ├─ code good? → END                                  │ │
│  │  └─ needs work? → generate_action (LOOP!)            │ │
│  │                                                        │ │
│  │  diagnose_error                                        │ │
│  │  • LLM analyzes failure                               │ │
│  │  • Suggests fixes                                     │ │
│  │  ↓                                                     │ │
│  │  route_after_diagnosis()                              │ │
│  │  ├─ can retry? → generate_action (LOOP!)             │ │
│  │  ├─ needs help? → request_help_interrupt             │ │
│  │  └─ give up? → END                                    │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│  Available Tools:                                            │
│  ├─ validate_code: Check C# syntax & best practices         │
│  ├─ search_nx_docs: Search NX Open documentation            │
│  ├─ mark_step_completed: Update plan progress               │
│  ├─ update_plan: Request plan modifications                 │
│  └─ request_help: Ask for human assistance                  │
│                                                              │
│  Output: ProgrammerGraphState                                │
│  ├─ generated_code: GeneratedCode                            │
│  │   ├─ code: str (complete C#)                             │
│  │   ├─ class_name: str                                     │
│  │   ├─ methods: list[str]                                  │
│  │   └─ dependencies: list[str]                             │
│  ├─ iteration_history: list[IterationRecord]                │
│  └─ stage: "reviewer"                                        │
│                                                              │
│  Key Features:                                               │
│  • Conditional routing (5 router functions)                  │
│  • Multiple feedback loops                                   │
│  • Tool autonomy (LLM chooses tools)                         │
│  • Error recovery with diagnosis                             │
│  • Iteration limiting (max 5)                                │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

#### Reviewer Agent (AGENTIC)

```
┌──────────────────────────────────────────────────────┐
│              Reviewer Agent (Agentic)                │
├──────────────────────────────────────────────────────┤
│  Purpose: Review and approve generated code          │
│                                                      │
│  Input:  ReviewerGraphState                          │
│  ├─ generated_code: GeneratedCode                    │
│  ├─ rules: list[ValidationRule]                      │
│  └─ review_count: int                                │
│                                                      │
│  Nodes & Routing:                                    │
│  ┌────────────────────────────────────────────────┐ │
│  │  review_code                                   │ │
│  │  • LLM analyzes code quality                  │ │
│  │  • Checks completeness                        │ │
│  │  • Validates against rules                    │ │
│  │  • Checks NX Open API usage                   │ │
│  │  ↓                                             │ │
│  │  route_after_review()                         │ │
│  │  ├─ needs changes? → prepare_revision_request │ │
│  │  └─ approved? → finalize_code                 │ │
│  │                                                │ │
│  │  prepare_revision_request                     │ │
│  │  • Format feedback for programmer             │ │
│  │  • Set needs_revision = True                  │ │
│  │  → Supervisor routes to Programmer (LOOP!)    │ │
│  │                                                │ │
│  │  finalize_code                                │ │
│  │  • Mark as approved                           │ │
│  │  • Set needs_revision = False                 │ │
│  │  → END                                         │ │
│  └────────────────────────────────────────────────┘ │
│                                                      │
│  Output: ReviewerGraphState                          │
│  ├─ review_feedback: ReviewFeedback                  │
│  │   ├─ approved: bool                              │
│  │   ├─ issues: list[str]                           │
│  │   └─ suggestions: list[str]                      │
│  ├─ approved: bool                                   │
│  ├─ needs_revision: bool                             │
│  ├─ review_count: int (incremented)                 │
│  └─ stage: "programmer" | "done"                     │
│                                                      │
│  Feedback Loop:                                      │
│  • Max 5 review iterations                           │
│  • After max, accepts code as-is                     │
│  • Sends detailed feedback to programmer             │
│                                                      │
└──────────────────────────────────────────────────────┘
```

---

## 4. Database Structure

### 4.1 Current Implementation (In-Memory)

**Storage:** Python dict
**Lifecycle:** Lost on server restart
**Location:** `apps/api/src/main.py` (line 40)

```python
jobs: Dict[str, Dict[str, Any]] = {
    "<job_id>": {
        "job_id": str,
        "status": str,  # pending | processing | completed | failed
        "created_at": str (ISO 8601),
        "completed_at": str | null,
        "rules_text": str,
        "error": str | null,
        "code": str | null,
        "class_name": str | null,
        "methods": list[str] | null,
        "dependencies": list[str] | null,
        "review_feedback": ReviewFeedback | null,
        "approved": bool,
        "revision_count": int,
        "iteration_history": list[dict],
        "code_available": bool
    }
}
```

### 4.2 Proposed Production Schema (PostgreSQL)

```sql
-- Jobs Table
CREATE TABLE jobs (
    job_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    status VARCHAR(20) NOT NULL CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE,
    rules_text TEXT NOT NULL,
    error TEXT,
    revision_count INTEGER DEFAULT 0,
    approved BOOLEAN DEFAULT FALSE,
    code_available BOOLEAN DEFAULT FALSE,
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
);

-- Validation Rules Table
CREATE TABLE validation_rules (
    rule_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_id UUID REFERENCES jobs(job_id) ON DELETE CASCADE,
    rule_content TEXT NOT NULL,
    rule_category VARCHAR(50),
    rule_order INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_job_id (job_id)
);

-- Generated Code Table
CREATE TABLE generated_code (
    code_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_id UUID UNIQUE REFERENCES jobs(job_id) ON DELETE CASCADE,
    code TEXT NOT NULL,
    class_name VARCHAR(255),
    line_count INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Code Methods Table (1-to-many)
CREATE TABLE code_methods (
    method_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code_id UUID REFERENCES generated_code(code_id) ON DELETE CASCADE,
    method_name VARCHAR(255) NOT NULL,
    method_order INTEGER,
    INDEX idx_code_id (code_id)
);

-- Code Dependencies Table (1-to-many)
CREATE TABLE code_dependencies (
    dependency_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code_id UUID REFERENCES generated_code(code_id) ON DELETE CASCADE,
    dependency_name VARCHAR(255) NOT NULL,
    INDEX idx_code_id (code_id)
);

-- Code Generation Plan Table
CREATE TABLE code_plans (
    plan_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_id UUID UNIQUE REFERENCES jobs(job_id) ON DELETE CASCADE,
    strategy TEXT NOT NULL,
    validation_approach TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Plan Steps Table (1-to-many)
CREATE TABLE plan_steps (
    step_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    plan_id UUID REFERENCES code_plans(plan_id) ON DELETE CASCADE,
    step_order INTEGER NOT NULL,
    description TEXT NOT NULL,
    completed BOOLEAN DEFAULT FALSE,
    outcome TEXT,
    INDEX idx_plan_id (plan_id)
);

-- Review Feedback Table
CREATE TABLE review_feedback (
    feedback_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_id UUID REFERENCES jobs(job_id) ON DELETE CASCADE,
    review_number INTEGER NOT NULL,
    approved BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_job_id (job_id)
);

-- Review Issues Table (1-to-many)
CREATE TABLE review_issues (
    issue_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    feedback_id UUID REFERENCES review_feedback(feedback_id) ON DELETE CASCADE,
    issue_text TEXT NOT NULL,
    issue_order INTEGER
);

-- Review Suggestions Table (1-to-many)
CREATE TABLE review_suggestions (
    suggestion_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    feedback_id UUID REFERENCES review_feedback(feedback_id) ON DELETE CASCADE,
    suggestion_text TEXT NOT NULL,
    suggestion_order INTEGER
);

-- Iteration History Table
CREATE TABLE iteration_history (
    iteration_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_id UUID REFERENCES jobs(job_id) ON DELETE CASCADE,
    iteration_number INTEGER NOT NULL,
    action VARCHAR(100) NOT NULL,
    result TEXT,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_job_id (job_id),
    INDEX idx_timestamp (timestamp)
);

-- Agent Sessions Table (for debugging)
CREATE TABLE agent_sessions (
    session_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_id UUID REFERENCES jobs(job_id) ON DELETE CASCADE,
    agent_type VARCHAR(50) NOT NULL,  -- manager, planner, programmer, reviewer
    status VARCHAR(20) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_job_id (job_id),
    INDEX idx_agent_type (agent_type)
);
```

### 4.3 Alternative: MongoDB Schema

```javascript
// jobs collection
{
  _id: ObjectId,
  job_id: UUID,
  status: String,  // pending | processing | completed | failed
  created_at: ISODate,
  completed_at: ISODate | null,

  // Input
  rules_text: String,
  rules: [
    {
      id: String,
      content: String,
      category: String
    }
  ],

  // Plan
  plan: {
    strategy: String,
    steps: [
      {
        id: String,
        description: String,
        completed: Boolean,
        outcome: String | null
      }
    ],
    nx_open_apis: [String],
    validation_approach: String
  },

  // Generated Code
  generated_code: {
    code: String,
    class_name: String,
    methods: [String],
    dependencies: [String]
  },

  // Review
  review_feedback: {
    approved: Boolean,
    issues: [String],
    suggestions: [String]
  },

  // Metadata
  revision_count: Number,
  approved: Boolean,
  code_available: Boolean,

  // History
  iteration_history: [
    {
      iteration_number: Number,
      action: String,
      result: String,
      timestamp: ISODate
    }
  ],

  // Error handling
  error: String | null
}
```

**Indexes:**
```javascript
db.jobs.createIndex({ "job_id": 1 }, { unique: true })
db.jobs.createIndex({ "status": 1 })
db.jobs.createIndex({ "created_at": -1 })
db.jobs.createIndex({ "generated_code.class_name": 1 })
```

---

## 5. API Specification

### 5.1 REST API Endpoints

#### **GET /** - Web UI
```
Returns: HTML page with web interface
Status: 200 OK
```

#### **POST /generate** - Generate from Text

**Request:**
```json
{
  "rules_text": "All holes must have minimum diameter of 5mm\nWall thickness must be at least 3mm",
  "job_id": "optional-custom-id"  // Optional
}
```

**Response:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "created_at": "2025-01-09T10:30:00Z",
  "completed_at": null,
  "error": null,
  "code_available": false
}
```

**Status Codes:**
- `200 OK` - Job created successfully
- `400 Bad Request` - Invalid input
- `500 Internal Server Error` - Server error

#### **POST /upload** - Upload Rules File

**Request:**
```
Content-Type: multipart/form-data
file: <.txt or .md file>
```

**Response:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "created_at": "2025-01-09T10:30:00Z",
  "completed_at": null,
  "error": null,
  "code_available": false
}
```

**Status Codes:**
- `200 OK` - Upload successful
- `400 Bad Request` - Invalid file type or encoding
- `500 Internal Server Error` - Server error

#### **GET /status/{job_id}** - Get Job Status

**Response:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "created_at": "2025-01-09T10:30:00Z",
  "completed_at": "2025-01-09T10:32:15Z",
  "error": null,
  "code_available": true
}
```

**Status Values:**
- `pending` - Job queued, not started
- `processing` - Agents are working
- `completed` - Code generated successfully
- `failed` - Error occurred

**Status Codes:**
- `200 OK` - Status retrieved
- `404 Not Found` - Job ID not found

#### **GET /code/{job_id}** - Download Generated Code

**Response:**
```
Content-Type: text/plain
Content-Disposition: attachment; filename="NXValidator.cs"

using System;
using NXOpen;
...
```

**Status Codes:**
- `200 OK` - Code file returned
- `404 Not Found` - Job not found or code not available
- `400 Bad Request` - Job not completed

#### **GET /jobs** - List All Jobs

**Response:**
```json
{
  "total": 15,
  "jobs": [
    {
      "job_id": "550e8400-e29b-41d4-a716-446655440000",
      "status": "completed",
      "created_at": "2025-01-09T10:30:00Z",
      "completed_at": "2025-01-09T10:32:15Z",
      "code_available": true
    },
    ...
  ]
}
```

**Status Codes:**
- `200 OK` - Jobs list returned

### 5.2 Data Models (Pydantic)

```python
# Request Models
class GenerateRequest(BaseModel):
    rules_text: str
    job_id: Optional[str] = None

# Response Models
class JobStatus(BaseModel):
    job_id: str
    status: str  # pending, processing, completed, failed
    created_at: str
    completed_at: Optional[str] = None
    error: Optional[str] = None
    code_available: bool = False

# Domain Models (packages/shared/src/types.py)
class ValidationRule(BaseModel):
    id: str
    content: str
    category: Optional[str] = None

class PlanStep(BaseModel):
    id: str
    description: str
    completed: bool = False
    outcome: Optional[str] = None

class CodeGenerationPlan(BaseModel):
    strategy: str
    steps: list[PlanStep]
    nx_open_apis: list[str]
    validation_approach: str

class GeneratedCode(BaseModel):
    code: str
    class_name: str
    methods: list[str]
    dependencies: list[str]

class ReviewFeedback(BaseModel):
    approved: bool
    issues: list[str] = []
    suggestions: list[str] = []

class IterationRecord(BaseModel):
    iteration_number: int
    action: str
    result: str
    timestamp: str
```

---

## 6. Agent Architecture

### 6.1 State Management

All agents share a base `GraphState` with LangGraph's `add_messages` reducer:

```python
class GraphState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]  # Accumulates messages
    rules_text: str
    rules: list[ValidationRule]
    error: Optional[str]
    context_notes: list[str]
    iteration_history: list[IterationRecord]
```

**Message Types:**
- `HumanMessage` - User/system input
- `AIMessage` - LLM responses
- `SystemMessage` - System prompts
- `ToolMessage` - Tool execution results

### 6.2 Agentic Workflow

```
START
  │
  ▼
┌─────────────┐
│   MANAGER   │  Parse rules from natural language
│   (Linear)  │  → rules: list[ValidationRule]
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   PLANNER   │  Create code generation strategy
│   (Linear)  │  → plan: CodeGenerationPlan
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ PROGRAMMER  │◄──────┐  Generate C# code with tools
│  (Agentic)  │       │  • validate_code
│             │       │  • search_nx_docs
│  Max 5      │       │  • mark_step_completed
│  iterations │       │  • update_plan
└──────┬──────┘       │  • request_help
       │              │
       ▼              │
┌─────────────┐       │
│  REVIEWER   │       │  Review code quality
│  (Agentic)  │       │
│             │───────┘  If needs_revision = True
│  Max 5      │          (FEEDBACK LOOP!)
│  reviews    │
└──────┬──────┘
       │
       ▼
      END
  (Code approved or max iterations reached)
```

### 6.3 Tool Ecosystem

**Location:** `apps/agent/src/tools/`

#### validate_code

```python
@tool
def validate_code(code: str) -> str:
    """
    Validate C# NX Open code for syntax errors and best practices.

    Args:
        code: C# source code to validate

    Returns:
        Validation results with errors and warnings
    """
```

**Checks:**
- C# syntax correctness
- NX Open API usage patterns
- Best practices (error handling, null checks)
- Required using statements

#### search_nx_docs

```python
@tool
def search_nx_docs(query: str) -> str:
    """
    Search NX Open API documentation.

    Args:
        query: Search query (API name, class, method)

    Returns:
        Relevant documentation excerpts
    """
```

**Sources:**
- NX Open API reference (embedded)
- Common patterns and examples
- Method signatures and usage

#### mark_step_completed

```python
@tool
def mark_step_completed(step_id: str, outcome: str) -> str:
    """
    Mark a plan step as completed.

    Args:
        step_id: ID of the plan step
        outcome: Result of completing the step

    Returns:
        Confirmation message
    """
```

#### update_plan

```python
@tool
def update_plan(change_request: str) -> str:
    """
    Request modifications to the code generation plan.

    Args:
        change_request: Description of needed changes

    Returns:
        Acknowledgment or updated plan
    """
```

#### request_help

```python
@tool
def request_help(issue: str) -> str:
    """
    Request human assistance when stuck.

    Args:
        issue: Description of the problem

    Returns:
        Help request confirmation
    """
```

**Note:** Currently a placeholder. Production implementation would use LangGraph's interrupt mechanism.

### 6.4 LLM Configuration

**Model:** OpenAI GPT-4o
**Temperature:** 0 (deterministic)
**Tool Binding:** `llm.bind_tools(tools)` with `tool_choice="auto"`

```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model="gpt-4o",
    temperature=0,
    openai_api_key=os.getenv("OPENAI_API_KEY")
)

# Tool autonomy
llm_with_tools = llm.bind_tools([
    validate_code,
    search_nx_docs,
    mark_step_completed,
    update_plan,
    request_help
])
```

---

## 7. Frontend Architecture

### 7.1 User Flow

```
┌──────────────────────────────────────────────────────────┐
│                    USER JOURNEY                          │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  1. User Input                                           │
│     ┌────────────────────────────────────────┐          │
│     │ Option A: Upload .txt/.md file        │          │
│     │           (drag & drop or browse)      │          │
│     │                                        │          │
│     │ Option B: Type rules in text area     │          │
│     └────────────────────────────────────────┘          │
│                      │                                   │
│                      ▼                                   │
│  2. Submit Request                                       │
│     ┌────────────────────────────────────────┐          │
│     │ Click "Generate C# Code" button       │          │
│     │ → POST /upload or POST /generate       │          │
│     │ → Receive job_id                       │          │
│     └────────────────────────────────────────┘          │
│                      │                                   │
│                      ▼                                   │
│  3. Poll Status (every 2 seconds)                        │
│     ┌────────────────────────────────────────┐          │
│     │ GET /status/{job_id}                  │          │
│     │                                        │          │
│     │ Display:                               │          │
│     │ • Spinner animation                    │          │
│     │ • Progress bar (25%, 75%, 100%)        │          │
│     │ • Status text                          │          │
│     │   - "Initializing..." (pending)        │          │
│     │   - "Generating code..." (processing)  │          │
│     │   - "Completed!" (completed)           │          │
│     └────────────────────────────────────────┘          │
│                      │                                   │
│                      ▼                                   │
│  4. Fetch Generated Code                                 │
│     ┌────────────────────────────────────────┐          │
│     │ GET /code/{job_id}                    │          │
│     │ → Receive .cs file content             │          │
│     └────────────────────────────────────────┘          │
│                      │                                   │
│                      ▼                                   │
│  5. Display Results                                      │
│     ┌────────────────────────────────────────┐          │
│     │ Show:                                  │          │
│     │ • Class name                           │          │
│     │ • Method count                         │          │
│     │ • Line count                           │          │
│     │ • Code preview (syntax highlighted)    │          │
│     │ • Copy button                          │          │
│     │ • Download button                      │          │
│     └────────────────────────────────────────┘          │
│                      │                                   │
│                      ▼                                   │
│  6. Actions                                              │
│     ┌────────────────────────────────────────┐          │
│     │ • Copy to clipboard                    │          │
│     │ • Download as .cs file                 │          │
│     │ • Start new generation                 │          │
│     │ • View job history                     │          │
│     └────────────────────────────────────────┘          │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

### 7.2 Frontend Components

```javascript
// State Management (app.js)
let currentJobId = null;
let statusCheckInterval = null;

// Key Functions:

// 1. File Upload Handler
function handleFileSelect(file) {
    // Validate file type (.txt, .md)
    // Display file info
    // Store in fileInput element
}

// 2. Generate Code (async)
async function generateCode() {
    // Determine input type (file or text)
    // POST to /upload or /generate
    // Receive job_id
    // Show status section
    // Start polling
}

// 3. Status Polling
function startStatusPolling() {
    // Poll every 2 seconds
    // GET /status/{job_id}
    // Update UI (progress bar, status text)
    // If completed → fetchGeneratedCode()
    // If failed → showError()
}

// 4. Fetch Generated Code (async)
async function fetchGeneratedCode() {
    // GET /code/{job_id}
    // Parse code (extract class name, methods, lines)
    // Display in results section
    // Stop polling
}

// 5. Copy to Clipboard
function copyCode() {
    // navigator.clipboard.writeText()
    // Show "✅ Copied!" feedback
}

// 6. Download Code (async)
async function downloadCode() {
    // GET /code/{job_id} as blob
    // Create download link
    // Trigger download
}

// 7. Load Jobs History (async)
async function loadJobsHistory() {
    // GET /jobs
    // Display last 10 jobs
    // Show status badges
    // Click to reload job
}
```

### 7.3 Real-time Updates

**Polling Strategy:**
```javascript
// Poll every 2 seconds during processing
setInterval(async () => {
    const status = await fetch(`/status/${jobId}`);
    updateUI(status);

    if (status === 'completed' || status === 'failed') {
        clearInterval(statusCheckInterval);
    }
}, 2000);
```

**Alternative: Server-Sent Events (SSE)**
```python
# Future enhancement
@app.get("/stream/{job_id}")
async def stream_status(job_id: str):
    async def event_generator():
        while True:
            status = get_job_status(job_id)
            yield f"data: {json.dumps(status)}\n\n"
            if status['status'] in ['completed', 'failed']:
                break
            await asyncio.sleep(1)

    return StreamingResponse(event_generator(), media_type="text/event-stream")
```

---

## 8. External Dependencies

### 8.1 OpenAI API

**Purpose:** LLM for code generation and reasoning
**Model:** GPT-4o
**Usage:**

```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model="gpt-4o",
    temperature=0,
    openai_api_key=os.getenv("OPENAI_API_KEY")
)
```

**API Calls per Job:**
- Manager: 1-2 calls (rule parsing)
- Planner: 1-2 calls (plan creation)
- Programmer: 3-10 calls (code generation + tools)
- Reviewer: 1-3 calls (code review)

**Total:** ~6-17 API calls per job

**Cost Estimation (GPT-4o):**
- Input: $2.50 per 1M tokens
- Output: $10.00 per 1M tokens
- Average job: ~10K input + 3K output tokens
- Cost per job: ~$0.05-$0.10

### 8.2 LangSmith (Optional)

**Purpose:** Debugging, tracing, monitoring
**Configuration:**

```bash
LANGSMITH_API_KEY=your_key
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=nx-code-generator
```

**Features:**
- Trace agent execution
- Debug tool calls
- Monitor LLM responses
- View conversation history
- Performance analytics

### 8.3 NX Open API Documentation

**Embedded Reference:** `apps/agent/src/utils/nx_open_reference.py`

**Contents:**
- Common NX Open classes and methods
- Usage patterns
- Code examples
- Best practices

**Used By:** `search_nx_docs` tool

---

## 9. Deployment Architecture

### 9.1 Development Setup

```
┌──────────────────────────────────────────┐
│         Local Development                │
├──────────────────────────────────────────┤
│                                          │
│  Terminal 1: FastAPI Server              │
│  $ python run.py                         │
│  → http://localhost:8000                 │
│                                          │
│  Terminal 2: LangGraph Studio (optional) │
│  $ langgraph dev                         │
│  → http://localhost:8123                 │
│                                          │
│  Browser:                                │
│  → http://localhost:8000 (Web UI)        │
│                                          │
└──────────────────────────────────────────┘
```

**Requirements:**
- Python 3.11+
- OpenAI API key in `.env`
- Dependencies: `poetry install` or `pip install -r requirements.txt`

### 9.2 Production Deployment

#### Option A: Single Server (Docker)

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY pyproject.toml poetry.lock ./
RUN pip install poetry && poetry install --no-dev

# Copy application
COPY . .

# Expose port
EXPOSE 8000

# Run server
CMD ["python", "run.py"]
```

```yaml
# docker-compose.yml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - DATABASE_URL=${DATABASE_URL}
    depends_on:
      - postgres
    restart: unless-stopped

  postgres:
    image: postgres:15
    environment:
      - POSTGRES_DB=nx_code_gen
      - POSTGRES_USER=admin
      - POSTGRES_PASSWORD=secret
    volumes:
      - pgdata:/var/lib/postgresql/data
    restart: unless-stopped

  nginx:
    image: nginx:latest
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - api
    restart: unless-stopped

volumes:
  pgdata:
```

#### Option B: Cloud Platform (AWS)

```
┌─────────────────────────────────────────────────────┐
│                  AWS Architecture                   │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌──────────────────────────────────────────────┐  │
│  │  Route 53 (DNS)                              │  │
│  └───────────────────┬──────────────────────────┘  │
│                      │                              │
│  ┌──────────────────▼──────────────────────────┐  │
│  │  CloudFront (CDN)                           │  │
│  │  - Static assets caching                    │  │
│  │  - SSL/TLS termination                      │  │
│  └───────────────────┬──────────────────────────┘  │
│                      │                              │
│  ┌──────────────────▼──────────────────────────┐  │
│  │  Application Load Balancer                  │  │
│  └───────────────────┬──────────────────────────┘  │
│                      │                              │
│  ┌──────────────────▼──────────────────────────┐  │
│  │  ECS Fargate (Containers)                   │  │
│  │  ┌──────────────────────────────────────┐  │  │
│  │  │  FastAPI Container (Auto-scaling)    │  │  │
│  │  │  - Min: 2 instances                  │  │  │
│  │  │  - Max: 10 instances                 │  │  │
│  │  │  - CPU: 2 vCPU                       │  │  │
│  │  │  - Memory: 4GB                       │  │  │
│  │  └──────────────────────────────────────┘  │  │
│  └──────────────────┬───────────────────────────┘  │
│                     │                               │
│  ┌─────────────────▼────────────────────────────┐  │
│  │  RDS PostgreSQL                              │  │
│  │  - Multi-AZ deployment                       │  │
│  │  - Automated backups                         │  │
│  │  - Read replicas                             │  │
│  └──────────────────────────────────────────────┘  │
│                                                     │
│  ┌──────────────────────────────────────────────┐  │
│  │  ElastiCache Redis (optional)                │  │
│  │  - Session caching                           │  │
│  │  - Job status caching                        │  │
│  └──────────────────────────────────────────────┘  │
│                                                     │
│  ┌──────────────────────────────────────────────┐  │
│  │  S3                                          │  │
│  │  - Generated code storage                    │  │
│  │  - Static assets                             │  │
│  └──────────────────────────────────────────────┘  │
│                                                     │
│  ┌──────────────────────────────────────────────┐  │
│  │  Secrets Manager                             │  │
│  │  - OpenAI API key                            │  │
│  │  - Database credentials                      │  │
│  └──────────────────────────────────────────────┘  │
│                                                     │
│  ┌──────────────────────────────────────────────┐  │
│  │  CloudWatch                                  │  │
│  │  - Logs aggregation                          │  │
│  │  - Metrics & alarms                          │  │
│  │  - Dashboards                                │  │
│  └──────────────────────────────────────────────┘  │
│                                                     │
└─────────────────────────────────────────────────────┘
```

#### Option C: AWS Serverless (Lambda + DynamoDB)

**Architecture:**

```
┌─────────────────────────────────────────────────────────┐
│           AWS Serverless Architecture                   │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Route 53 → API Gateway (REST/HTTP API)         │  │
│  │  - /generate, /upload, /status, /code, /jobs    │  │
│  │  - API key authentication (optional)             │  │
│  │  - Request validation                            │  │
│  │  - CORS configuration                            │  │
│  └───────────────────┬──────────────────────────────┘  │
│                      │                                  │
│  ┌──────────────────▼──────────────────────────────┐  │
│  │  AWS Lambda Functions                           │  │
│  │                                                  │  │
│  │  ┌────────────────────────────────────────────┐ │  │
│  │  │  api_handler (Python 3.11)                 │ │  │
│  │  │  - Memory: 1024 MB                         │ │  │
│  │  │  - Timeout: 30 seconds                     │ │  │
│  │  │  - Handles: POST /generate, POST /upload   │ │  │
│  │  │  - Creates job record in DynamoDB          │ │  │
│  │  │  - Triggers code_generator via SQS         │ │  │
│  │  │  - Returns job_id immediately              │ │  │
│  │  └────────────────────────────────────────────┘ │  │
│  │                                                  │  │
│  │  ┌────────────────────────────────────────────┐ │  │
│  │  │  code_generator (Python 3.11)              │ │  │
│  │  │  - Memory: 3008 MB (max for Lambda)        │ │  │
│  │  │  - Timeout: 15 minutes (max for Lambda)    │ │  │
│  │  │  - Triggered by: SQS messages              │ │  │
│  │  │  - Runs: Supervisor Graph                  │ │  │
│  │  │  - Updates: DynamoDB job status            │ │  │
│  │  │  - Stores: Generated code in S3            │ │  │
│  │  │  - Concurrency: Reserved 10 instances      │ │  │
│  │  └────────────────────────────────────────────┘ │  │
│  │                                                  │  │
│  │  ┌────────────────────────────────────────────┐ │  │
│  │  │  status_handler (Python 3.11)              │ │  │
│  │  │  - Memory: 512 MB                          │ │  │
│  │  │  - Timeout: 10 seconds                     │ │  │
│  │  │  - Handles: GET /status/{job_id}           │ │  │
│  │  │  - Reads from: DynamoDB                    │ │  │
│  │  └────────────────────────────────────────────┘ │  │
│  │                                                  │  │
│  │  ┌────────────────────────────────────────────┐ │  │
│  │  │  code_handler (Python 3.11)                │ │  │
│  │  │  - Memory: 512 MB                          │ │  │
│  │  │  - Timeout: 10 seconds                     │ │  │
│  │  │  - Handles: GET /code/{job_id}             │ │  │
│  │  │  - Reads from: S3                          │ │  │
│  │  │  - Returns: Presigned URL or file content  │ │  │
│  │  └────────────────────────────────────────────┘ │  │
│  │                                                  │  │
│  │  ┌────────────────────────────────────────────┐ │  │
│  │  │  jobs_handler (Python 3.11)                │ │  │
│  │  │  - Memory: 512 MB                          │ │  │
│  │  │  - Timeout: 10 seconds                     │ │  │
│  │  │  - Handles: GET /jobs                      │ │  │
│  │  │  - Reads from: DynamoDB (GSI query)        │ │  │
│  │  └────────────────────────────────────────────┘ │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │  SQS Queue (Standard)                            │  │
│  │  - Name: code-generation-queue                   │  │
│  │  - Visibility timeout: 15 minutes                │  │
│  │  - Dead letter queue enabled                     │  │
│  │  - Triggers code_generator Lambda               │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │  DynamoDB Tables                                 │  │
│  │                                                   │  │
│  │  Table: Jobs                                     │  │
│  │  ├─ Partition Key: job_id (String)               │  │
│  │  ├─ Attributes:                                  │  │
│  │  │  ├─ status (String)                           │  │
│  │  │  ├─ created_at (Number, timestamp)            │  │
│  │  │  ├─ completed_at (Number, timestamp)          │  │
│  │  │  ├─ rules_text (String)                       │  │
│  │  │  ├─ error (String)                            │  │
│  │  │  ├─ code_s3_key (String)                      │  │
│  │  │  ├─ class_name (String)                       │  │
│  │  │  ├─ revision_count (Number)                   │  │
│  │  │  ├─ approved (Boolean)                        │  │
│  │  │  └─ iteration_history (List)                  │  │
│  │  ├─ GSI: status-created_at-index                 │  │
│  │  │  └─ For querying by status                    │  │
│  │  ├─ TTL: expires_at (30 days)                    │  │
│  │  └─ Billing: On-Demand or Provisioned            │  │
│  │                                                   │  │
│  │  Table: CodePlans                                │  │
│  │  ├─ Partition Key: job_id (String)               │  │
│  │  ├─ Attributes:                                  │  │
│  │  │  ├─ strategy (String)                         │  │
│  │  │  ├─ steps (List of Maps)                      │  │
│  │  │  ├─ nx_open_apis (List)                       │  │
│  │  │  └─ validation_approach (String)              │  │
│  │  └─ TTL: expires_at (30 days)                    │  │
│  │                                                   │  │
│  │  Table: ReviewFeedback                           │  │
│  │  ├─ Partition Key: job_id (String)               │  │
│  │  ├─ Sort Key: review_number (Number)             │  │
│  │  ├─ Attributes:                                  │  │
│  │  │  ├─ approved (Boolean)                        │  │
│  │  │  ├─ issues (List)                             │  │
│  │  │  └─ suggestions (List)                        │  │
│  │  └─ TTL: expires_at (30 days)                    │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │  S3 Buckets                                      │  │
│  │                                                   │  │
│  │  Bucket: nx-code-generator-output                │  │
│  │  ├─ Path structure: {job_id}/code.cs             │  │
│  │  ├─ Lifecycle: Delete after 30 days              │  │
│  │  ├─ Encryption: AES-256                          │  │
│  │  └─ Versioning: Enabled                          │  │
│  │                                                   │  │
│  │  Bucket: nx-code-generator-static (optional)     │  │
│  │  ├─ Web UI assets                                │  │
│  │  ├─ CloudFront distribution                      │  │
│  │  └─ Public read access                           │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Secrets Manager                                 │  │
│  │  ├─ Secret: nx-code-gen/openai-api-key           │  │
│  │  ├─ Secret: nx-code-gen/langsmith-key (optional) │  │
│  │  └─ Rotation: Manual                             │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │  CloudWatch                                      │  │
│  │  ├─ Lambda logs (auto-created)                   │  │
│  │  ├─ Custom metrics                               │  │
│  │  ├─ Alarms (Lambda errors, DDB throttling)       │  │
│  │  └─ Dashboards                                   │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │  IAM Roles                                       │  │
│  │  ├─ LambdaExecutionRole                          │  │
│  │  │  ├─ DynamoDB read/write                       │  │
│  │  │  ├─ S3 read/write                             │  │
│  │  │  ├─ SQS send/receive                          │  │
│  │  │  ├─ Secrets Manager read                      │  │
│  │  │  └─ CloudWatch Logs write                     │  │
│  │  └─ APIGatewayRole                               │  │
│  │     └─ CloudWatch Logs write                     │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

**Infrastructure as Code (Terraform):**

```hcl
# main.tf
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}

# DynamoDB Tables
resource "aws_dynamodb_table" "jobs" {
  name           = "nx-code-gen-jobs"
  billing_mode   = "PAY_PER_REQUEST"  # or "PROVISIONED"
  hash_key       = "job_id"

  attribute {
    name = "job_id"
    type = "S"
  }

  attribute {
    name = "status"
    type = "S"
  }

  attribute {
    name = "created_at"
    type = "N"
  }

  global_secondary_index {
    name            = "status-created_at-index"
    hash_key        = "status"
    range_key       = "created_at"
    projection_type = "ALL"
  }

  ttl {
    attribute_name = "expires_at"
    enabled        = true
  }

  tags = {
    Application = "NX-Code-Generator"
  }
}

resource "aws_dynamodb_table" "code_plans" {
  name         = "nx-code-gen-plans"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "job_id"

  attribute {
    name = "job_id"
    type = "S"
  }

  ttl {
    attribute_name = "expires_at"
    enabled        = true
  }
}

resource "aws_dynamodb_table" "review_feedback" {
  name         = "nx-code-gen-reviews"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "job_id"
  range_key    = "review_number"

  attribute {
    name = "job_id"
    type = "S"
  }

  attribute {
    name = "review_number"
    type = "N"
  }

  ttl {
    attribute_name = "expires_at"
    enabled        = true
  }
}

# S3 Buckets
resource "aws_s3_bucket" "code_output" {
  bucket = "nx-code-generator-output-${random_id.bucket_suffix.hex}"

  tags = {
    Application = "NX-Code-Generator"
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "code_output_lifecycle" {
  bucket = aws_s3_bucket.code_output.id

  rule {
    id     = "delete-after-30-days"
    status = "Enabled"

    expiration {
      days = 30
    }
  }
}

resource "aws_s3_bucket_versioning" "code_output_versioning" {
  bucket = aws_s3_bucket.code_output.id

  versioning_configuration {
    status = "Enabled"
  }
}

# SQS Queue
resource "aws_sqs_queue" "code_generation" {
  name                       = "nx-code-generation-queue"
  visibility_timeout_seconds = 900  # 15 minutes
  message_retention_seconds  = 86400  # 1 day

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.code_generation_dlq.arn
    maxReceiveCount     = 3
  })

  tags = {
    Application = "NX-Code-Generator"
  }
}

resource "aws_sqs_queue" "code_generation_dlq" {
  name = "nx-code-generation-dlq"

  tags = {
    Application = "NX-Code-Generator"
  }
}

# Secrets Manager
resource "aws_secretsmanager_secret" "openai_key" {
  name        = "nx-code-gen/openai-api-key"
  description = "OpenAI API key for code generation"
}

# IAM Role for Lambda
resource "aws_iam_role" "lambda_execution" {
  name = "nx-code-gen-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRole"
      Effect = "Allow"
      Principal = {
        Service = "lambda.amazonaws.com"
      }
    }]
  })
}

resource "aws_iam_role_policy" "lambda_policy" {
  name = "nx-code-gen-lambda-policy"
  role = aws_iam_role.lambda_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:PutItem",
          "dynamodb:UpdateItem",
          "dynamodb:Query",
          "dynamodb:Scan"
        ]
        Resource = [
          aws_dynamodb_table.jobs.arn,
          "${aws_dynamodb_table.jobs.arn}/index/*",
          aws_dynamodb_table.code_plans.arn,
          aws_dynamodb_table.review_feedback.arn
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject"
        ]
        Resource = "${aws_s3_bucket.code_output.arn}/*"
      },
      {
        Effect = "Allow"
        Action = [
          "sqs:SendMessage",
          "sqs:ReceiveMessage",
          "sqs:DeleteMessage",
          "sqs:GetQueueAttributes"
        ]
        Resource = aws_sqs_queue.code_generation.arn
      },
      {
        Effect = "Allow"
        Action = [
          "secretsmanager:GetSecretValue"
        ]
        Resource = aws_secretsmanager_secret.openai_key.arn
      },
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:*:*:*"
      }
    ]
  })
}

# Lambda Functions
resource "aws_lambda_function" "api_handler" {
  filename         = "lambda_deployment/api_handler.zip"
  function_name    = "nx-code-gen-api-handler"
  role            = aws_iam_role.lambda_execution.arn
  handler         = "handler.lambda_handler"
  runtime         = "python3.11"
  timeout         = 30
  memory_size     = 1024

  environment {
    variables = {
      DYNAMODB_JOBS_TABLE = aws_dynamodb_table.jobs.name
      SQS_QUEUE_URL       = aws_sqs_queue.code_generation.url
    }
  }

  layers = [aws_lambda_layer_version.dependencies.arn]
}

resource "aws_lambda_function" "code_generator" {
  filename         = "lambda_deployment/code_generator.zip"
  function_name    = "nx-code-gen-generator"
  role            = aws_iam_role.lambda_execution.arn
  handler         = "handler.lambda_handler"
  runtime         = "python3.11"
  timeout         = 900  # 15 minutes
  memory_size     = 3008  # Max for Lambda

  environment {
    variables = {
      DYNAMODB_JOBS_TABLE  = aws_dynamodb_table.jobs.name
      DYNAMODB_PLANS_TABLE = aws_dynamodb_table.code_plans.name
      S3_OUTPUT_BUCKET     = aws_s3_bucket.code_output.bucket
      OPENAI_SECRET_ARN    = aws_secretsmanager_secret.openai_key.arn
    }
  }

  reserved_concurrent_executions = 10

  layers = [aws_lambda_layer_version.dependencies.arn]
}

resource "aws_lambda_event_source_mapping" "sqs_trigger" {
  event_source_arn = aws_sqs_queue.code_generation.arn
  function_name    = aws_lambda_function.code_generator.arn
  batch_size       = 1
}

# API Gateway
resource "aws_apigatewayv2_api" "api" {
  name          = "nx-code-generator-api"
  protocol_type = "HTTP"

  cors_configuration {
    allow_origins = ["*"]
    allow_methods = ["GET", "POST", "OPTIONS"]
    allow_headers = ["*"]
  }
}

resource "aws_apigatewayv2_stage" "prod" {
  api_id      = aws_apigatewayv2_api.api.id
  name        = "prod"
  auto_deploy = true
}

# Lambda Layers (dependencies)
resource "aws_lambda_layer_version" "dependencies" {
  filename            = "lambda_layers/dependencies.zip"
  layer_name          = "nx-code-gen-dependencies"
  compatible_runtimes = ["python3.11"]
}

resource "random_id" "bucket_suffix" {
  byte_length = 8
}

# Outputs
output "api_endpoint" {
  value = aws_apigatewayv2_stage.prod.invoke_url
}

output "jobs_table_name" {
  value = aws_dynamodb_table.jobs.name
}

output "s3_bucket_name" {
  value = aws_s3_bucket.code_output.bucket
}
```

**Lambda Handler Example (api_handler):**

```python
# lambda_deployment/api_handler/handler.py
import json
import os
import uuid
import boto3
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
sqs = boto3.client('sqs')

jobs_table = dynamodb.Table(os.environ['DYNAMODB_JOBS_TABLE'])
queue_url = os.environ['SQS_QUEUE_URL']

def lambda_handler(event, context):
    """Handle API Gateway requests."""

    route_key = event.get('routeKey', '')

    if route_key == 'POST /generate':
        return handle_generate(event)
    elif route_key == 'POST /upload':
        return handle_upload(event)
    else:
        return {
            'statusCode': 404,
            'body': json.dumps({'error': 'Not found'})
        }

def handle_generate(event):
    """Handle POST /generate request."""
    body = json.loads(event.get('body', '{}'))
    rules_text = body.get('rules_text', '')

    if not rules_text:
        return {
            'statusCode': 400,
            'body': json.dumps({'error': 'rules_text is required'})
        }

    # Create job
    job_id = str(uuid.uuid4())
    created_at = int(datetime.now().timestamp())
    expires_at = created_at + (30 * 24 * 60 * 60)  # 30 days TTL

    job_item = {
        'job_id': job_id,
        'status': 'pending',
        'created_at': created_at,
        'rules_text': rules_text,
        'code_available': False,
        'expires_at': expires_at
    }

    # Save to DynamoDB
    jobs_table.put_item(Item=job_item)

    # Send to SQS for async processing
    sqs.send_message(
        QueueUrl=queue_url,
        MessageBody=json.dumps({
            'job_id': job_id,
            'rules_text': rules_text
        })
    )

    return {
        'statusCode': 200,
        'body': json.dumps({
            'job_id': job_id,
            'status': 'pending',
            'created_at': datetime.fromtimestamp(created_at).isoformat(),
            'code_available': False
        })
    }
```

**Lambda Handler Example (code_generator):**

```python
# lambda_deployment/code_generator/handler.py
import json
import os
import boto3
from datetime import datetime

# Import your agent code
from graphs.supervisor.graph import graph as supervisor_graph

dynamodb = boto3.resource('dynamodb')
s3 = boto3.client('s3')
secrets = boto3.client('secretsmanager')

jobs_table = dynamodb.Table(os.environ['DYNAMODB_JOBS_TABLE'])
s3_bucket = os.environ['S3_OUTPUT_BUCKET']

def lambda_handler(event, context):
    """Process code generation from SQS trigger."""

    # Get OpenAI API key from Secrets Manager
    secret = secrets.get_secret_value(SecretId=os.environ['OPENAI_SECRET_ARN'])
    os.environ['OPENAI_API_KEY'] = json.loads(secret['SecretString'])['api_key']

    for record in event['Records']:
        message = json.loads(record['body'])
        job_id = message['job_id']
        rules_text = message['rules_text']

        try:
            # Update status to processing
            jobs_table.update_item(
                Key={'job_id': job_id},
                UpdateExpression='SET #status = :status',
                ExpressionAttributeNames={'#status': 'status'},
                ExpressionAttributeValues={':status': 'processing'}
            )

            # Run supervisor graph
            result = await supervisor_graph.ainvoke({
                'messages': [],
                'rules_text': rules_text,
                'rules': [],
                'error': None,
                'context_notes': [],
                'iteration_history': [],
                'job_id': job_id,
                'request_type': 'generate_code',
                'stage': 'manager',
                'programmer_revision_count': 0
            })

            if result.get('error'):
                raise Exception(result['error'])

            generated_code = result.get('generated_code')

            # Save code to S3
            s3_key = f"{job_id}/code.cs"
            s3.put_object(
                Bucket=s3_bucket,
                Key=s3_key,
                Body=generated_code.code.encode('utf-8'),
                ContentType='text/plain'
            )

            # Update DynamoDB
            jobs_table.update_item(
                Key={'job_id': job_id},
                UpdateExpression='''
                    SET #status = :status,
                        completed_at = :completed_at,
                        code_s3_key = :s3_key,
                        class_name = :class_name,
                        code_available = :available,
                        approved = :approved,
                        revision_count = :revision_count
                ''',
                ExpressionAttributeNames={'#status': 'status'},
                ExpressionAttributeValues={
                    ':status': 'completed',
                    ':completed_at': int(datetime.now().timestamp()),
                    ':s3_key': s3_key,
                    ':class_name': generated_code.class_name,
                    ':available': True,
                    ':approved': result.get('approved', False),
                    ':revision_count': result.get('programmer_revision_count', 0)
                }
            )

        except Exception as e:
            # Update status to failed
            jobs_table.update_item(
                Key={'job_id': job_id},
                UpdateExpression='SET #status = :status, error = :error, completed_at = :completed_at',
                ExpressionAttributeNames={'#status': 'status'},
                ExpressionAttributeValues={
                    ':status': 'failed',
                    ':error': str(e),
                    ':completed_at': int(datetime.now().timestamp())
                }
            )

    return {'statusCode': 200}
```

**Cost Estimation (Serverless):**

| Service | Usage | Monthly Cost |
|---------|-------|--------------|
| **Lambda** | 1000 requests/day @ 30s avg | $3-5 |
| **Lambda** | code_generator @ 3GB, 5min | $15-25 |
| **DynamoDB** | On-demand, 1000 requests/day | $2-4 |
| **S3** | 1000 files @ 50KB each | $0.50 |
| **API Gateway** | 1000 requests/day | $1-2 |
| **Secrets Manager** | 1 secret | $0.40 |
| **CloudWatch** | Logs + metrics | $5-10 |
| **SQS** | 1000 messages/day | $0.50 |
| **Total** | | **$27-47/month** |

**Benefits:**
- ✅ No server management
- ✅ Auto-scaling (0 to thousands)
- ✅ Pay-per-use pricing
- ✅ High availability built-in
- ✅ Serverless simplicity

**Limitations:**
- ⚠️ 15-minute Lambda timeout (long jobs may fail)
- ⚠️ Cold starts (first request slower)
- ⚠️ 3GB Lambda memory limit
- ⚠️ Requires packaging dependencies as layers

#### Option D: Kubernetes (GKE/EKS)

```yaml
# kubernetes/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nx-code-generator
spec:
  replicas: 3
  selector:
    matchLabels:
      app: nx-code-generator
  template:
    metadata:
      labels:
        app: nx-code-generator
    spec:
      containers:
      - name: api
        image: your-registry/nx-code-generator:latest
        ports:
        - containerPort: 8000
        env:
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: openai-api-key
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
---
apiVersion: v1
kind: Service
metadata:
  name: nx-code-generator-service
spec:
  selector:
    app: nx-code-generator
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: nx-code-generator-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: nx-code-generator
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

### 9.3 Scaling Strategies

#### Horizontal Scaling

**Current Bottleneck:** Single-process FastAPI server

**Solution 1: Multiple Workers**
```bash
# Using Gunicorn with Uvicorn workers
gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

**Solution 2: Container Orchestration**
- Deploy multiple API containers
- Load balancer distributes requests
- Auto-scaling based on CPU/memory/queue size

#### Vertical Scaling

**Increase Resources:**
- More CPU cores for concurrent job processing
- More memory for LangGraph state management
- Faster disk I/O for database operations

#### Queue-Based Processing

**Implement Task Queue:**

```python
# Using Celery + Redis
from celery import Celery

celery_app = Celery('nx_code_gen', broker='redis://localhost:6379/0')

@celery_app.task
def process_code_generation(job_id: str, rules_text: str):
    """Background task for code generation."""
    result = await supervisor_graph.ainvoke(...)
    save_to_database(job_id, result)
```

**Benefits:**
- Decouple API from processing
- Better resource utilization
- Retry failed jobs
- Priority queue support

### 9.4 Monitoring & Observability

**Metrics to Track:**
```yaml
System Metrics:
  - CPU usage
  - Memory usage
  - Disk I/O
  - Network throughput

Application Metrics:
  - Request rate (requests/second)
  - Response time (p50, p95, p99)
  - Error rate (4xx, 5xx)
  - Active jobs count

Business Metrics:
  - Jobs created per hour
  - Jobs completed per hour
  - Success rate (%)
  - Average generation time
  - Agent iteration counts
  - Feedback loop frequency

LLM Metrics:
  - API calls per job
  - Token usage (input/output)
  - Cost per job
  - LLM latency
```

**Logging Strategy:**
```python
import logging
import structlog

# Structured logging
logger = structlog.get_logger()

logger.info(
    "job_started",
    job_id=job_id,
    rules_count=len(rules),
    timestamp=datetime.now().isoformat()
)

logger.info(
    "agent_completed",
    job_id=job_id,
    agent="programmer",
    iteration=iteration,
    duration_ms=duration
)
```

---

## 10. Technology Stack

### 10.1 Backend

| Technology | Version | Purpose |
|------------|---------|---------|
| **Python** | 3.11+ | Core language |
| **FastAPI** | 0.115.0+ | REST API framework |
| **Uvicorn** | 0.32.0+ | ASGI server |
| **LangGraph** | 0.2.60+ | Agent orchestration |
| **LangChain** | 0.3.26+ | LLM framework |
| **LangChain-OpenAI** | 0.5.10+ | OpenAI integration |
| **Pydantic** | 2.10.0+ | Data validation |
| **Python-Multipart** | 0.0.20+ | File upload handling |
| **HTTPX** | 0.28.0+ | HTTP client |

### 10.2 Frontend

| Technology | Purpose |
|------------|---------|
| **HTML5** | Structure |
| **CSS3** | Styling |
| **Vanilla JavaScript** | Interactivity |
| **Fetch API** | HTTP requests |

**No frameworks** - Keeps bundle size minimal

### 10.3 Development Tools

| Tool | Version | Purpose |
|------|---------|---------|
| **Poetry** | - | Dependency management |
| **Black** | 24.10.0+ | Code formatting |
| **Ruff** | 0.8.0+ | Linting |
| **mypy** | 1.13.0+ | Type checking |
| **pytest** | 8.3.0+ | Testing |
| **pytest-asyncio** | 0.24.0+ | Async test support |

### 10.4 External Services

| Service | Purpose | Required |
|---------|---------|----------|
| **OpenAI API** | GPT-4o LLM | ✅ Yes |
| **LangSmith** | Tracing/debugging | ❌ Optional |
| **PostgreSQL** | Database (production) | ⚠️ Recommended |
| **Redis** | Caching (production) | ❌ Optional |

### 10.5 Infrastructure (Production)

| Component | Options |
|-----------|---------|
| **Hosting** | AWS, GCP, Azure, DigitalOcean |
| **Containers** | Docker, Kubernetes |
| **Database** | PostgreSQL, MongoDB |
| **Cache** | Redis, Memcached |
| **Load Balancer** | Nginx, AWS ALB, GCP Load Balancer |
| **CDN** | CloudFront, Cloudflare |
| **Monitoring** | CloudWatch, Datadog, Prometheus |

---

## Appendix: Flow Diagrams

### A. Complete Request Flow

```
User
 │
 ├─ Uploads file / Enters text
 │
 ▼
Web UI (JavaScript)
 │
 ├─ POST /upload or POST /generate
 │
 ▼
FastAPI Server
 │
 ├─ Create Job (UUID, status=pending)
 ├─ Store in jobs dict
 ├─ Return job_id
 │
 ▼
BackgroundTask: run_code_generation()
 │
 ├─ Update status = "processing"
 │
 ▼
Supervisor Graph
 │
 ├─ run_manager() → Parse rules
 │
 ├─ run_planner() → Create plan
 │
 ├─ run_programmer() → Generate code
 │   │
 │   ├─ generate_action (LLM + tools)
 │   ├─ handle_tool_response
 │   ├─ extract_code
 │   └─ check_iteration_limit
 │
 ├─ run_reviewer() → Review code
 │   │
 │   ├─ review_code (LLM analysis)
 │   └─ If needs_revision → BACK to run_programmer()
 │
 ▼
Job Complete
 │
 ├─ Store generated_code
 ├─ Update status = "completed"
 ├─ Set code_available = True
 │
 ▼
Web UI (Polling)
 │
 ├─ GET /status/{job_id} (every 2s)
 ├─ Sees status = "completed"
 │
 ├─ GET /code/{job_id}
 ├─ Displays code preview
 │
 ▼
User downloads .cs file
```

### B. Error Handling Flow

```
Error Occurs
 │
 ├─ In Agent Node
 │
 ▼
Set state.error = error_message
 │
 ▼
diagnose_error node
 │
 ├─ LLM analyzes error
 ├─ Suggests fixes
 │
 ▼
route_after_diagnosis()
 │
 ├─ Can retry? → Back to generate_action
 ├─ Need help? → request_help_interrupt
 └─ Give up? → END
     │
     ▼
Supervisor ends
 │
 ├─ Update job status = "failed"
 ├─ Store error message
 │
 ▼
Web UI displays error
```

---

## Conclusion

This architecture provides:

✅ **Scalability** - Horizontal scaling via containers
✅ **Reliability** - Error handling and retry mechanisms
✅ **Maintainability** - Modular agent design
✅ **Observability** - Logging, tracing, metrics
✅ **Quality** - Built-in code review and validation
✅ **Extensibility** - Easy to add new agents/tools

For questions or contributions, see the [README.md](README.md) and [CLAUDE.md](CLAUDE.md).
