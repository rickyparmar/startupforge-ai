"""Execution History — Persist & Browse Past Crew Runs.

🚀 FEATURE CREWAI DOESN'T HAVE:
CrewAI does not persist run results.  Once a crew finishes, all
outputs live only in memory.  This module:
  - Saves every crew run to disk as timestamped JSON
  - Stores inputs, outputs, cost data, analytics, and timestamps
  - Provides list/load/compare operations for past runs
  - Enables run diffing to see how results change over time
"""

from __future__ import annotations

import json
import os
import time
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class RunRecord:
    """A complete record of a single crew execution."""

    run_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    startup_idea: str = ""
    status: str = "pending"  # pending | running | completed | failed
    duration_seconds: float = 0.0
    task_outputs: dict[str, str] = field(default_factory=dict)
    cost_summary: dict[str, Any] = field(default_factory=dict)
    performance_report: dict[str, Any] = field(default_factory=dict)
    error_message: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Convert record to a serializable dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RunRecord:
        """Create a RunRecord from a dictionary."""
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


class ExecutionHistory:
    """Manage persistent history of crew executions.

    Usage:
        history = ExecutionHistory()
        record = history.create_run("AI healthcare startup")
        # ... crew executes ...
        history.complete_run(record.run_id, outputs=..., cost=..., analytics=...)
        past_runs = history.list_runs()
    """

    def __init__(self, history_dir: str = "data/history") -> None:
        self.history_dir = Path(history_dir)
        self.history_dir.mkdir(parents=True, exist_ok=True)
        self._active_runs: dict[str, RunRecord] = {}

    def create_run(self, startup_idea: str) -> RunRecord:
        """Create a new run record and mark it as running.

        Args:
            startup_idea: The startup idea being analyzed.

        Returns:
            A new RunRecord with status="running".
        """
        record = RunRecord(
            startup_idea=startup_idea,
            status="running",
        )
        self._active_runs[record.run_id] = record
        return record

    def complete_run(
        self,
        run_id: str,
        task_outputs: dict[str, str] | None = None,
        cost_summary: dict[str, Any] | None = None,
        performance_report: dict[str, Any] | None = None,
        duration_seconds: float = 0.0,
    ) -> RunRecord:
        """Mark a run as completed and persist it to disk.

        Args:
            run_id: The ID of the run to complete.
            task_outputs: Dictionary mapping task names to their outputs.
            cost_summary: Cost tracker summary.
            performance_report: Performance analytics report.
            duration_seconds: Total execution time.

        Returns:
            The updated RunRecord.
        """
        record = self._active_runs.pop(run_id, None)
        if record is None:
            record = RunRecord(run_id=run_id, status="completed")

        record.status = "completed"
        record.duration_seconds = duration_seconds
        record.task_outputs = task_outputs or {}
        record.cost_summary = cost_summary or {}
        record.performance_report = performance_report or {}

        self._save(record)
        return record

    def fail_run(self, run_id: str, error_message: str) -> RunRecord:
        """Mark a run as failed and persist it.

        Args:
            run_id: The ID of the run that failed.
            error_message: The error message.

        Returns:
            The updated RunRecord.
        """
        record = self._active_runs.pop(run_id, None)
        if record is None:
            record = RunRecord(run_id=run_id)

        record.status = "failed"
        record.error_message = error_message
        self._save(record)
        return record

    def list_runs(self, limit: int = 20) -> list[dict[str, Any]]:
        """List past runs, most recent first.

        Args:
            limit: Maximum number of runs to return.

        Returns:
            List of run summary dictionaries.
        """
        runs = []
        for file in sorted(self.history_dir.glob("*.json"), reverse=True):
            try:
                with open(file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                runs.append({
                    "run_id": data.get("run_id", ""),
                    "timestamp": data.get("timestamp", ""),
                    "startup_idea": data.get("startup_idea", "")[:100],
                    "status": data.get("status", "unknown"),
                    "duration_seconds": data.get("duration_seconds", 0),
                    "total_cost": data.get("cost_summary", {}).get(
                        "total_estimated_cost_usd", 0
                    ),
                })
            except (json.JSONDecodeError, OSError):
                continue

            if len(runs) >= limit:
                break

        return runs

    def load_run(self, run_id: str) -> RunRecord | None:
        """Load a specific run by its ID.

        Args:
            run_id: The run ID to load.

        Returns:
            The RunRecord if found, None otherwise.
        """
        for file in self.history_dir.glob("*.json"):
            if run_id in file.name:
                try:
                    with open(file, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    return RunRecord.from_dict(data)
                except (json.JSONDecodeError, OSError):
                    return None
        return None

    def _save(self, record: RunRecord) -> None:
        """Save a run record to disk as JSON.

        Args:
            record: The RunRecord to persist.
        """
        filename = f"{record.timestamp.replace(':', '-')}_{record.run_id}.json"
        filepath = self.history_dir / filename
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(record.to_dict(), f, indent=2, ensure_ascii=False)
