"""Performance Analytics — Agent & Task Performance Metrics.

🚀 FEATURE CREWAI DOESN'T HAVE:
CrewAI provides basic verbose logging but does NOT offer:
  - Per-task execution time tracking
  - Agent retry/error rate monitoring
  - Bottleneck detection across tasks
  - Output quality scoring
  - Performance comparison across runs

This module wraps crew execution to capture granular timing,
success/failure rates, and quality metrics per agent and task.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class TaskMetric:
    """Performance metrics for a single task execution."""

    task_description: str
    agent_role: str
    start_time: float = 0.0
    end_time: float = 0.0
    execution_time_seconds: float = 0.0
    success: bool = True
    error_message: str = ""
    output_length: int = 0
    retry_count: int = 0
    quality_score: float = 0.0  # 0-100


class PerformanceAnalytics:
    """Track and analyze agent and task performance.

    Usage:
        analytics = PerformanceAnalytics()
        analytics.start_task("Market Research", "CEO Agent")
        # ... task executes ...
        analytics.end_task("Market Research", output="...", success=True)
        report = analytics.get_report()
    """

    def __init__(self) -> None:
        self.metrics: list[TaskMetric] = []
        self._active: dict[str, TaskMetric] = {}
        self._crew_start_time: float = time.time()

    def start_task(self, task_desc: str, agent_role: str) -> None:
        """Mark the start of a task execution.

        Args:
            task_desc: Short description of the task.
            agent_role: The role of the agent executing the task.
        """
        metric = TaskMetric(
            task_description=task_desc[:80],
            agent_role=agent_role,
            start_time=time.time(),
        )
        self._active[task_desc[:80]] = metric

    def end_task(
        self,
        task_desc: str,
        output: str = "",
        success: bool = True,
        error_message: str = "",
        retry_count: int = 0,
    ) -> TaskMetric:
        """Mark the end of a task execution and calculate metrics.

        Args:
            task_desc: Short description of the task.
            output: The task's output string.
            success: Whether the task completed successfully.
            error_message: Error message if task failed.
            retry_count: Number of retries before completion.

        Returns:
            The completed TaskMetric.
        """
        key = task_desc[:80]
        metric = self._active.pop(key, None)

        if metric is None:
            # Task wasn't started — create a retroactive record
            metric = TaskMetric(
                task_description=key,
                agent_role="unknown",
                start_time=time.time(),
            )

        metric.end_time = time.time()
        metric.execution_time_seconds = round(
            metric.end_time - metric.start_time, 2
        )
        metric.success = success
        metric.error_message = error_message
        metric.output_length = len(output)
        metric.retry_count = retry_count
        metric.quality_score = self._score_output(output)

        self.metrics.append(metric)
        return metric

    def _score_output(self, output: str) -> float:
        """Heuristic quality score for agent output (0-100).

        Scores based on:
          - Length (longer ≠ better, but too short is bad)
          - Structure (presence of headers, bullets, numbers)
          - Specificity (contains numbers/percentages)

        Args:
            output: The agent's output text.

        Returns:
            A quality score from 0 to 100.
        """
        if not output:
            return 0.0

        score = 0.0

        # Length scoring (sweet spot: 500-3000 chars)
        length = len(output)
        if length < 100:
            score += 10
        elif length < 500:
            score += 25
        elif length < 3000:
            score += 40
        else:
            score += 35  # Very long might be verbose

        # Structure scoring
        if "**" in output or "##" in output:
            score += 15  # Has formatting
        if "- " in output or "* " in output:
            score += 10  # Has bullet points
        if any(c.isdigit() for c in output):
            score += 10  # Contains numbers

        # Specificity scoring
        specificity_markers = ["%", "$", "M", "B", "revenue", "growth", "market"]
        matches = sum(1 for m in specificity_markers if m in output)
        score += min(matches * 5, 25)

        return min(score, 100.0)

    def get_report(self) -> dict[str, Any]:
        """Generate a comprehensive performance report.

        Returns:
            Dictionary with overall metrics, per-agent and per-task breakdowns,
            and bottleneck analysis.
        """
        total_time = time.time() - self._crew_start_time
        success_count = sum(1 for m in self.metrics if m.success)
        total_count = len(self.metrics)

        # Per-agent aggregation
        by_agent: dict[str, dict[str, Any]] = {}
        for m in self.metrics:
            if m.agent_role not in by_agent:
                by_agent[m.agent_role] = {
                    "tasks_completed": 0,
                    "tasks_failed": 0,
                    "total_time_seconds": 0.0,
                    "avg_time_seconds": 0.0,
                    "avg_quality_score": 0.0,
                    "total_retries": 0,
                    "quality_scores": [],
                }
            agent = by_agent[m.agent_role]
            if m.success:
                agent["tasks_completed"] += 1
            else:
                agent["tasks_failed"] += 1
            agent["total_time_seconds"] += m.execution_time_seconds
            agent["total_retries"] += m.retry_count
            agent["quality_scores"].append(m.quality_score)

        # Calculate averages
        for agent_data in by_agent.values():
            total_tasks = agent_data["tasks_completed"] + agent_data["tasks_failed"]
            if total_tasks > 0:
                agent_data["avg_time_seconds"] = round(
                    agent_data["total_time_seconds"] / total_tasks, 2
                )
            scores = agent_data.pop("quality_scores")
            agent_data["avg_quality_score"] = (
                round(sum(scores) / len(scores), 1) if scores else 0.0
            )

        # Bottleneck detection (slowest task)
        bottleneck = None
        if self.metrics:
            slowest = max(self.metrics, key=lambda m: m.execution_time_seconds)
            bottleneck = {
                "task": slowest.task_description,
                "agent": slowest.agent_role,
                "time_seconds": slowest.execution_time_seconds,
            }

        return {
            "total_execution_time_seconds": round(total_time, 2),
            "tasks_completed": success_count,
            "tasks_failed": total_count - success_count,
            "success_rate_percent": (
                round((success_count / total_count) * 100, 1) if total_count else 0
            ),
            "avg_quality_score": (
                round(
                    sum(m.quality_score for m in self.metrics) / total_count, 1
                )
                if total_count
                else 0
            ),
            "bottleneck": bottleneck,
            "by_agent": by_agent,
            "task_details": [
                {
                    "task": m.task_description,
                    "agent": m.agent_role,
                    "time_seconds": m.execution_time_seconds,
                    "success": m.success,
                    "quality_score": m.quality_score,
                    "output_length": m.output_length,
                    "retries": m.retry_count,
                }
                for m in self.metrics
            ],
        }

    def format_report(self) -> str:
        """Return a human-readable performance report.

        Returns:
            Formatted multi-line string with performance breakdown.
        """
        r = self.get_report()
        lines = [
            "╔══════════════════════════════════════════════════╗",
            "║         📊 PERFORMANCE ANALYTICS                 ║",
            "╠══════════════════════════════════════════════════╣",
            f"║  Total Time:       {r['total_execution_time_seconds']}s{'':<25}║",
            f"║  Tasks Completed:  {r['tasks_completed']:<28} ║",
            f"║  Tasks Failed:     {r['tasks_failed']:<28} ║",
            f"║  Success Rate:     {r['success_rate_percent']}%{'':<26}║",
            f"║  Avg Quality:      {r['avg_quality_score']}/100{'':<23}║",
            "╠══════════════════════════════════════════════════╣",
        ]

        if r["bottleneck"]:
            b = r["bottleneck"]
            lines.append(
                f"║  ⚠ Bottleneck: {b['task'][:25]}  ({b['time_seconds']}s)  ║"
            )
            lines.append(
                "╠══════════════════════════════════════════════════╣"
            )

        lines.append("║  AGENT PERFORMANCE                               ║")
        lines.append("╠══════════════════════════════════════════════════╣")
        for agent, data in r["by_agent"].items():
            short = agent[:30]
            lines.append(
                f"║  {short:<30}                    ║"
            )
            lines.append(
                f"║    Done: {data['tasks_completed']}  "
                f"Avg: {data['avg_time_seconds']}s  "
                f"Quality: {data['avg_quality_score']}/100   ║"
            )

        lines.append("╚══════════════════════════════════════════════════╝")
        return "\n".join(lines)
