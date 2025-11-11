"""FastAPI application for NX Code Generator."""

from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks, Request
from fastapi.responses import FileResponse, JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Optional, Dict, Any
import tempfile
import uuid
from pathlib import Path
import asyncio
from datetime import datetime

# Import LangGraph supervisor graph
from graphs.supervisor.graph import graph as supervisor_graph, SupervisorState

app = FastAPI(
    title="NX Code Generator API",
    description="Generate C# NX Open validation code from natural language rules",
    version="0.1.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup static files and templates
ui_path = Path(__file__).parent.parent.parent / "ui"
app.mount("/static", StaticFiles(directory=str(ui_path / "static")), name="static")
templates = Jinja2Templates(directory=str(ui_path / "templates"))

# In-memory storage for jobs (in production, use a database)
jobs: Dict[str, Dict[str, Any]] = {}


class GenerateRequest(BaseModel):
    """Request to generate code from rules text."""

    rules_text: str
    job_id: Optional[str] = None


class JobStatus(BaseModel):
    """Status of a code generation job."""

    job_id: str
    status: str  # pending, processing, completed, failed
    created_at: str
    completed_at: Optional[str] = None
    error: Optional[str] = None
    code_available: bool = False


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Serve the web UI."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api")
async def api_root():
    """API root endpoint."""
    return {
        "name": "NX Code Generator API",
        "version": "0.1.0",
        "status": "running",
        "endpoints": {
            "generate": "POST /generate",
            "upload": "POST /upload",
            "status": "GET /status/{job_id}",
            "code": "GET /code/{job_id}",
            "jobs": "GET /jobs",
        },
    }


@app.post("/generate", response_model=JobStatus)
async def generate_code(request: GenerateRequest, background_tasks: BackgroundTasks):
    """
    Generate C# validation code from rules text.

    Args:
        request: GenerateRequest with rules text

    Returns:
        JobStatus with job_id to track progress
    """
    job_id = request.job_id or str(uuid.uuid4())

    # Create job record
    jobs[job_id] = {
        "job_id": job_id,
        "status": "pending",
        "created_at": datetime.now().isoformat(),
        "completed_at": None,
        "rules_text": request.rules_text,
        "error": None,
        "code": None,
        "code_available": False,
    }

    # Run code generation in background
    background_tasks.add_task(run_code_generation, job_id, request.rules_text)

    return JobStatus(
        job_id=job_id,
        status="pending",
        created_at=jobs[job_id]["created_at"],
        code_available=False,
    )


@app.post("/upload", response_model=JobStatus)
async def upload_rules_file(
    file: UploadFile = File(...), background_tasks: BackgroundTasks = None
):
    """
    Upload a rules text file and generate C# validation code.

    Args:
        file: Text file containing validation rules

    Returns:
        JobStatus with job_id to track progress
    """
    # Validate file type
    if not file.filename.endswith((".txt", ".md")):
        raise HTTPException(
            status_code=400, detail="Only .txt and .md files are supported"
        )

    # Read file content
    try:
        content = await file.read()
        rules_text = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must be UTF-8 encoded")

    if not rules_text.strip():
        raise HTTPException(status_code=400, detail="Rules file is empty")

    # Create generate request
    job_id = str(uuid.uuid4())
    request = GenerateRequest(rules_text=rules_text, job_id=job_id)

    return await generate_code(request, background_tasks)


@app.get("/status/{job_id}", response_model=JobStatus)
async def get_job_status(job_id: str):
    """
    Get the status of a code generation job.

    Args:
        job_id: The job ID to check

    Returns:
        JobStatus with current status
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    job = jobs[job_id]
    return JobStatus(
        job_id=job_id,
        status=job["status"],
        created_at=job["created_at"],
        completed_at=job["completed_at"],
        error=job["error"],
        code_available=job["code_available"],
    )


@app.get("/code/{job_id}")
async def get_generated_code(job_id: str):
    """
    Download the generated C# code for a job.

    Args:
        job_id: The job ID

    Returns:
        FileResponse with the .cs file
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    job = jobs[job_id]

    if job["status"] != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Job is not completed yet (status: {job['status']})",
        )

    if not job["code_available"] or not job["code"]:
        raise HTTPException(status_code=404, detail="Generated code not available")

    # Write code to temporary file
    temp_file = tempfile.NamedTemporaryFile(mode="w", suffix=".cs", delete=False)
    temp_file.write(job["code"])
    temp_file.close()

    # Return file
    class_name = job.get("class_name", "NXValidator")
    return FileResponse(
        temp_file.name, media_type="text/plain", filename=f"{class_name}.cs"
    )


@app.get("/jobs")
async def list_jobs():
    """
    List all code generation jobs.

    Returns:
        List of all jobs with their statuses
    """
    return {
        "total": len(jobs),
        "jobs": [
            {
                "job_id": job["job_id"],
                "status": job["status"],
                "created_at": job["created_at"],
                "completed_at": job["completed_at"],
                "code_available": job["code_available"],
            }
            for job in jobs.values()
        ],
    }


async def run_code_generation(job_id: str, rules_text: str):
    """
    Run the full code generation pipeline using the agentic supervisor graph.

    Args:
        job_id: The job ID
        rules_text: The validation rules text
    """
    try:
        jobs[job_id]["status"] = "processing"

        # Run the supervisor graph - it coordinates all agents with feedback loops
        supervisor_state: SupervisorState = {
            "messages": [],
            "rules_text": rules_text,
            "rules": [],
            "error": None,
            "context_notes": [],
            "iteration_history": [],
            "job_id": job_id,
            "request_type": "generate_code",
            "stage": "init",  # Start with init (not manager)
            "programmer_revision_count": 0,
            "graph_ticks": 0,
            "max_graph_ticks": 30,  # Increased to allow more iterations with feedback loops
            "stuck_count": 0,  # Initialize stuck detection
            "previous_issues": None,
        }

        # Configure with higher recursion limit for complex agentic workflows
        config = {
            "recursion_limit": 50,  # Higher limit needed for nested graphs
        }

        result = await supervisor_graph.ainvoke(supervisor_state, config)

        if result.get("error"):
            raise Exception(result["error"])

        # Extract results from the final state
        generated_code = result.get("generated_code")

        if not generated_code:
            raise Exception("No code was generated")

        # Store generated code
        jobs[job_id]["code"] = generated_code.code
        jobs[job_id]["class_name"] = generated_code.class_name
        jobs[job_id]["methods"] = generated_code.methods
        jobs[job_id]["dependencies"] = generated_code.dependencies
        jobs[job_id]["review_feedback"] = result.get("review_feedback")
        jobs[job_id]["approved"] = result.get("approved", False)
        jobs[job_id]["revision_count"] = result.get("programmer_revision_count", 0)
        jobs[job_id]["iteration_history"] = [
            {
                "iteration": record.iteration_number,
                "action": record.action,
                "result": record.result,
                "timestamp": record.timestamp,
            }
            for record in result.get("iteration_history", [])
        ]
        jobs[job_id]["code_available"] = True
        jobs[job_id]["status"] = "completed"
        jobs[job_id]["completed_at"] = datetime.now().isoformat()

    except Exception as e:
        jobs[job_id]["status"] = "failed"
        jobs[job_id]["error"] = str(e)
        jobs[job_id]["completed_at"] = datetime.now().isoformat()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
