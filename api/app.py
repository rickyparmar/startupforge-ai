"""StartupForge AI — FastAPI Backend.

REST API for triggering crew executions, checking status, browsing
history, and downloading reports.

Start with:
    uvicorn api.app:app --reload --port 8000
"""

from __future__ import annotations

import os
import sys
import threading
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

# Add parent directory to path so we can import our modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crew import run_crew
from features.execution_history import ExecutionHistory


# ── App Setup ──────────────────────────────────────────────────
app = FastAPI(
    title="StartupForge AI API",
    description=(
        "Multi-agent startup strategy generator powered by CrewAI. "
        "Submit a startup idea and get market research, business plans, "
        "and investor pitch decks from a team of AI agents."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store for active runs
_active_runs: dict[str, dict[str, Any]] = {}
_history = ExecutionHistory()


# ── Request / Response Models ──────────────────────────────────
class RunRequest(BaseModel):
    """Request body for starting a new crew run."""
    startup_idea: str = Field(
        ...,
        min_length=10,
        max_length=2000,
        description="Description of your startup idea",
        examples=["AI-powered healthcare diagnostics platform for rural clinics"],
    )
    verbose: bool = Field(
        default=False,
        description="Enable verbose agent logging",
    )


class RunResponse(BaseModel):
    """Response after starting a crew run."""
    run_id: str
    status: str
    message: str


class RunStatusResponse(BaseModel):
    """Response for checking run status."""
    run_id: str
    status: str
    startup_idea: str = ""
    duration_seconds: float = 0.0
    result: dict[str, Any] | None = None
    error: str | None = None


# ── Background Execution ──────────────────────────────────────
def _execute_crew_in_background(
    run_id: str, startup_idea: str, verbose: bool
) -> None:
    """Run the crew in a background thread.

    Args:
        run_id: Pre-assigned run ID for tracking.
        startup_idea: The startup idea to analyze.
        verbose: Whether to enable verbose logging.
    """
    try:
        result = run_crew(startup_idea, verbose=verbose)
        _active_runs[run_id] = {
            "status": "completed",
            "result": result,
        }
    except Exception as e:
        _active_runs[run_id] = {
            "status": "failed",
            "error": str(e),
        }


# ── API Endpoints ──────────────────────────────────────────────
@app.get("/", tags=["Health"])
async def root() -> dict[str, str]:
    """Health check endpoint."""
    return {
        "service": "StartupForge AI",
        "status": "running",
        "version": "1.0.0",
    }


@app.post("/api/run", response_model=RunResponse, tags=["Crew"])
async def start_run(request: RunRequest) -> RunResponse:
    """Start a new crew execution in the background.

    Submit a startup idea and the crew will begin generating
    market research, business plans, and pitch deck content.
    """
    import uuid

    run_id = str(uuid.uuid4())[:8]

    _active_runs[run_id] = {
        "status": "running",
        "startup_idea": request.startup_idea,
    }

    thread = threading.Thread(
        target=_execute_crew_in_background,
        args=(run_id, request.startup_idea, request.verbose),
        daemon=True,
    )
    thread.start()

    return RunResponse(
        run_id=run_id,
        status="running",
        message=f"Crew started! Track progress at /api/status/{run_id}",
    )


@app.get("/api/status/{run_id}", response_model=RunStatusResponse, tags=["Crew"])
async def get_status(run_id: str) -> RunStatusResponse:
    """Check the status of a crew execution."""
    run = _active_runs.get(run_id)
    if run is None:
        # Check history
        record = _history.load_run(run_id)
        if record:
            return RunStatusResponse(
                run_id=run_id,
                status=record.status,
                startup_idea=record.startup_idea,
                duration_seconds=record.duration_seconds,
                result=record.to_dict() if record.status == "completed" else None,
                error=record.error_message or None,
            )
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found")

    return RunStatusResponse(
        run_id=run_id,
        status=run["status"],
        startup_idea=run.get("startup_idea", ""),
        duration_seconds=run.get("result", {}).get("duration_seconds", 0),
        result=run.get("result"),
        error=run.get("error"),
    )


@app.get("/api/history", tags=["History"])
async def list_history(limit: int = 20) -> list[dict[str, Any]]:
    """List past crew executions, most recent first."""
    return _history.list_runs(limit=limit)


@app.get("/api/history/{run_id}", tags=["History"])
async def get_history_detail(run_id: str) -> dict[str, Any]:
    """Get full details of a past crew execution."""
    record = _history.load_run(run_id)
    if record is None:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found")
    return record.to_dict()


@app.get("/api/export/markdown/{run_id}", tags=["Export"])
async def export_markdown(run_id: str) -> FileResponse:
    """Download the Markdown report for a completed run."""
    # Check if the default export exists
    filepath = os.path.join("data", "exports", "full_report.md")
    if not os.path.exists(filepath):
        raise HTTPException(
            status_code=404,
            detail="Report not found. Run the crew first.",
        )
    return FileResponse(
        filepath,
        media_type="text/markdown",
        filename=f"startupforge_report_{run_id}.md",
    )


@app.get("/api/export/pdf/{run_id}", tags=["Export"])
async def export_pdf(run_id: str) -> FileResponse:
    """Download the PDF report for a completed run."""
    filepath = os.path.join("data", "exports", "full_report.pdf")
    if not os.path.exists(filepath):
        raise HTTPException(
            status_code=404,
            detail="PDF report not found. Ensure fpdf2 is installed.",
        )
    return FileResponse(
        filepath,
        media_type="application/pdf",
        filename=f"startupforge_report_{run_id}.pdf",
    )


@app.get("/api/analytics/{run_id}", tags=["Analytics"])
async def get_analytics(run_id: str) -> dict[str, Any]:
    """Get performance analytics and cost data for a run."""
    record = _history.load_run(run_id)
    if record is None:
        # Check active runs
        run = _active_runs.get(run_id)
        if run and run.get("result"):
            return {
                "cost": run["result"].get("cost_summary", {}),
                "performance": run["result"].get("analytics", {}),
            }
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found")

    return {
        "cost": record.cost_summary,
        "performance": record.performance_report,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
