"""Cost Tracker — Real-Time Token & Dollar Cost Tracking.

🚀 FEATURE CREWAI DOESN'T HAVE:
CrewAI tracks aggregate token usage but does NOT provide:
  - Per-agent cost breakdown
  - Per-task cost breakdown
  - Real-time cost accumulation during execution
  - Dollar cost estimation by model
  - Cost comparison across runs

This module intercepts CrewAI's step callbacks to track every LLM
call with granular per-agent, per-task cost attribution.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any


# Approximate pricing per 1K tokens (USD) — updated for mid-2025 models.
MODEL_PRICING: dict[str, dict[str, float]] = {
    "gpt-4o": {"input": 0.0025, "output": 0.01},
    "gpt-4o-mini": {"input": 0.00015, "output": 0.0006},
    "gpt-4-turbo": {"input": 0.01, "output": 0.03},
    "gpt-4": {"input": 0.03, "output": 0.06},
    "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015},
    "claude-3-opus": {"input": 0.015, "output": 0.075},
    "claude-3-sonnet": {"input": 0.003, "output": 0.015},
    "claude-3-haiku": {"input": 0.00025, "output": 0.00125},
    "default": {"input": 0.002, "output": 0.002},
}


@dataclass
class CostRecord:
    """A single LLM call cost record."""

    agent_role: str
    task_description: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    estimated_cost_usd: float = 0.0
    model_name: str = "unknown"
    timestamp: float = field(default_factory=time.time)


class CostTracker:
    """Tracks token usage and estimated cost across all crew execution.

    Usage:
        tracker = CostTracker(model_name="gpt-4o-mini")
        # Pass tracker.step_callback as step_callback to agents
        # After execution:
        summary = tracker.get_summary()
    """

    def __init__(self, model_name: str = "gpt-4o-mini") -> None:
        self.model_name = model_name
        self.records: list[CostRecord] = []
        self._pricing = MODEL_PRICING.get(
            model_name, MODEL_PRICING["default"]
        )
        self._start_time: float = time.time()

    def step_callback(self, step_output: Any) -> None:
        """Callback invoked after each agent step.

        Extracts token usage from the step output and records it.

        Args:
            step_output: The CrewAI step output object.
        """
        # CrewAI step outputs vary by executor; gracefully extract what we can.
        prompt_tokens = 0
        completion_tokens = 0
        agent_role = "unknown"
        task_desc = "unknown"

        # Try to extract from different output structures
        if hasattr(step_output, "output"):
            output = step_output.output
            if hasattr(output, "usage"):
                usage = output.usage
                prompt_tokens = getattr(usage, "prompt_tokens", 0) or 0
                completion_tokens = getattr(usage, "completion_tokens", 0) or 0

        # Try to get agent info
        if hasattr(step_output, "agent"):
            agent_role = getattr(step_output.agent, "role", "unknown")

        # Try to get task info
        if hasattr(step_output, "task"):
            task_desc = getattr(step_output.task, "description", "unknown")[:80]

        total_tokens = prompt_tokens + completion_tokens
        cost = (
            (prompt_tokens / 1000) * self._pricing["input"]
            + (completion_tokens / 1000) * self._pricing["output"]
        )

        self.records.append(
            CostRecord(
                agent_role=agent_role,
                task_description=task_desc,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                estimated_cost_usd=round(cost, 6),
                model_name=self.model_name,
            )
        )

    def record_usage(
        self,
        agent_role: str,
        task_description: str,
        prompt_tokens: int,
        completion_tokens: int,
    ) -> None:
        """Manually record token usage (e.g., from crew.usage_metrics).

        Args:
            agent_role: The role of the agent.
            task_description: Short task description.
            prompt_tokens: Number of input tokens.
            completion_tokens: Number of output tokens.
        """
        total_tokens = prompt_tokens + completion_tokens
        cost = (
            (prompt_tokens / 1000) * self._pricing["input"]
            + (completion_tokens / 1000) * self._pricing["output"]
        )
        self.records.append(
            CostRecord(
                agent_role=agent_role,
                task_description=task_description[:80],
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                estimated_cost_usd=round(cost, 6),
                model_name=self.model_name,
            )
        )

    def get_summary(self) -> dict[str, Any]:
        """Get a comprehensive cost summary.

        Returns:
            Dictionary with total costs, per-agent breakdown, and per-task
            breakdown.
        """
        total_prompt = sum(r.prompt_tokens for r in self.records)
        total_completion = sum(r.completion_tokens for r in self.records)
        total_tokens = sum(r.total_tokens for r in self.records)
        total_cost = sum(r.estimated_cost_usd for r in self.records)

        # Per-agent breakdown
        by_agent: dict[str, dict[str, Any]] = {}
        for r in self.records:
            if r.agent_role not in by_agent:
                by_agent[r.agent_role] = {
                    "prompt_tokens": 0,
                    "completion_tokens": 0,
                    "total_tokens": 0,
                    "estimated_cost_usd": 0.0,
                    "call_count": 0,
                }
            by_agent[r.agent_role]["prompt_tokens"] += r.prompt_tokens
            by_agent[r.agent_role]["completion_tokens"] += r.completion_tokens
            by_agent[r.agent_role]["total_tokens"] += r.total_tokens
            by_agent[r.agent_role]["estimated_cost_usd"] += r.estimated_cost_usd
            by_agent[r.agent_role]["call_count"] += 1

        # Per-task breakdown
        by_task: dict[str, dict[str, Any]] = {}
        for r in self.records:
            if r.task_description not in by_task:
                by_task[r.task_description] = {
                    "prompt_tokens": 0,
                    "completion_tokens": 0,
                    "total_tokens": 0,
                    "estimated_cost_usd": 0.0,
                    "call_count": 0,
                }
            by_task[r.task_description]["prompt_tokens"] += r.prompt_tokens
            by_task[r.task_description]["completion_tokens"] += r.completion_tokens
            by_task[r.task_description]["total_tokens"] += r.total_tokens
            by_task[r.task_description]["estimated_cost_usd"] += r.estimated_cost_usd
            by_task[r.task_description]["call_count"] += 1

        elapsed = time.time() - self._start_time

        return {
            "model": self.model_name,
            "total_prompt_tokens": total_prompt,
            "total_completion_tokens": total_completion,
            "total_tokens": total_tokens,
            "total_estimated_cost_usd": round(total_cost, 4),
            "total_llm_calls": len(self.records),
            "execution_time_seconds": round(elapsed, 2),
            "cost_per_minute_usd": round(
                (total_cost / (elapsed / 60)) if elapsed > 0 else 0, 4
            ),
            "by_agent": by_agent,
            "by_task": by_task,
        }

    def format_summary(self) -> str:
        """Return a human-readable cost summary string.

        Returns:
            Formatted multi-line string with cost breakdown.
        """
        s = self.get_summary()
        lines = [
            "╔══════════════════════════════════════════════════╗",
            "║           💰 COST TRACKER SUMMARY                ║",
            "╠══════════════════════════════════════════════════╣",
            f"║  Model:             {s['model']:<28} ║",
            f"║  Total Tokens:      {s['total_tokens']:<28,} ║",
            f"║    ├─ Prompt:       {s['total_prompt_tokens']:<28,} ║",
            f"║    └─ Completion:   {s['total_completion_tokens']:<28,} ║",
            f"║  Estimated Cost:    ${s['total_estimated_cost_usd']:<27} ║",
            f"║  LLM Calls:        {s['total_llm_calls']:<28} ║",
            f"║  Execution Time:   {s['execution_time_seconds']}s{'':<24} ║",
            "╠══════════════════════════════════════════════════╣",
            "║  COST BY AGENT                                   ║",
            "╠══════════════════════════════════════════════════╣",
        ]
        for agent, data in s["by_agent"].items():
            short_name = agent[:40]
            lines.append(
                f"║  {short_name:<20} ${data['estimated_cost_usd']:.4f}  "
                f"({data['total_tokens']:,} tokens) ║"
            )
        lines.append("╚══════════════════════════════════════════════════╝")
        return "\n".join(lines)
