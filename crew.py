"""Crew Orchestration — Assemble and Run the StartupForge AI Crew.

Wires together agents, tasks, and custom features (cost tracking,
analytics, guardrails, history, export) into a single executable
crew.
"""

from __future__ import annotations

import os
import sys
import time
from typing import Any

# Force UTF-8 encoding for stdout and stderr to prevent UnicodeEncodeError on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from dotenv import load_dotenv
from crewai import Crew, Process

from agents.ceo_agent import create_ceo_agent
from agents.finance_agent import create_finance_agent
from agents.marketing_agent import create_marketing_agent
from agents.developer_agent import create_developer_agent

from tasks.market_research import create_market_research_task
from tasks.business_plan import create_business_plan_task
from tasks.pitch_deck import create_pitch_deck_task

from features.cost_tracker import CostTracker
from features.performance_analytics import PerformanceAnalytics
from features.execution_history import ExecutionHistory
from features.export_report import ReportExporter
from features.guardrails import OutputGuardrails


# Load environment variables
load_dotenv()


def build_crew(
    startup_idea: str,
    verbose: bool = True,
    model_name: str | None = None,
) -> dict[str, Any]:
    """Build and return the crew along with all supporting objects.

    Args:
        startup_idea: The startup idea to analyze.
        verbose: Whether to enable verbose agent logging.
        model_name: Override the default LLM model name.

    Returns:
        Dictionary containing the crew instance and all feature objects.
    """
    model = model_name or os.getenv("OPENAI_MODEL_NAME", "gpt-4o-mini")

    # ── Create Agents ──────────────────────────────────────────────
    ceo = create_ceo_agent(verbose=verbose)
    finance = create_finance_agent(verbose=verbose)
    marketing = create_marketing_agent(verbose=verbose)
    developer = create_developer_agent(verbose=verbose)

    # ── Create Tasks ───────────────────────────────────────────────
    market_research_task = create_market_research_task(ceo, marketing, startup_idea)
    business_plan_task = create_business_plan_task(ceo, finance, startup_idea)
    pitch_deck_task = create_pitch_deck_task(ceo, developer, startup_idea)

    # Wire task context chains (sequential dependency)
    business_plan_task.context = [market_research_task]
    pitch_deck_task.context = [market_research_task, business_plan_task]

    # ── Initialize Custom Features ─────────────────────────────────
    cost_tracker = CostTracker(model_name=model)
    analytics = PerformanceAnalytics()
    history = ExecutionHistory()
    exporter = ReportExporter(startup_idea=startup_idea)

    # Build guardrails
    guardrails = OutputGuardrails()
    guardrails.add_min_length_check(300)
    guardrails.add_no_placeholder_check()
    guardrails.add_number_density_check(min_numbers=3)

    # ── Assemble Crew ──────────────────────────────────────────────
    crew = Crew(
        agents=[ceo, finance, marketing, developer],
        tasks=[market_research_task, business_plan_task, pitch_deck_task],
        process=Process.sequential,
        verbose=verbose,
        memory=True,
        step_callback=cost_tracker.step_callback,
    )

    return {
        "crew": crew,
        "agents": {"ceo": ceo, "finance": finance, "marketing": marketing, "developer": developer},
        "tasks": {
            "market_research": market_research_task,
            "business_plan": business_plan_task,
            "pitch_deck": pitch_deck_task,
        },
        "cost_tracker": cost_tracker,
        "analytics": analytics,
        "history": history,
        "exporter": exporter,
        "guardrails": guardrails,
        "startup_idea": startup_idea,
    }


def run_crew(startup_idea: str, verbose: bool = True) -> dict[str, Any]:
    """Execute the full StartupForge AI crew pipeline.

    This is the main entry point.  It:
    1. Builds the crew with all agents, tasks, and features
    2. Creates a history record
    3. Runs the crew with performance tracking
    4. Validates outputs with guardrails
    5. Exports reports (Markdown + PDF)
    6. Persists the run to history
    7. Returns all results

    Args:
        startup_idea: The startup idea to analyze.
        verbose: Whether to enable verbose logging.

    Returns:
        Dictionary with all results, costs, analytics, and file paths.
    """
    print("\n" + "=" * 60)
    print("🚀 STARTUPFORGE AI — Launching Crew")
    print("=" * 60)
    print(f"📝 Startup Idea: {startup_idea}")
    print("=" * 60 + "\n")

    # Build everything
    components = build_crew(startup_idea, verbose=verbose)
    crew = components["crew"]
    cost_tracker = components["cost_tracker"]
    analytics = components["analytics"]
    history = components["history"]
    exporter = components["exporter"]
    guardrails = components["guardrails"]
    tasks = components["tasks"]

    # Create history record
    run_record = history.create_run(startup_idea)

    start_time = time.time()
    task_outputs: dict[str, str] = {}
    task_names = ["Market Research", "Business Plan", "Pitch Deck"]

    try:
        # Track task performance
        for name in task_names:
            analytics.start_task(name, "crew")

        # ── Execute Crew ───────────────────────────────────────────
        print("🤖 Agents are working on your startup strategy...\n")
        result = crew.kickoff()

        # ── Collect Outputs ────────────────────────────────────────
        duration = time.time() - start_time

        # Extract individual task outputs
        for task_key, task_obj in tasks.items():
            output = ""
            if hasattr(task_obj, "output") and task_obj.output:
                if hasattr(task_obj.output, "raw"):
                    output = task_obj.output.raw
                else:
                    output = str(task_obj.output)
            display_name = task_key.replace("_", " ").title()
            task_outputs[display_name] = output

        # End performance tracking
        for name in task_names:
            output_text = task_outputs.get(name, "")
            analytics.end_task(name, output=output_text, success=True)

        # Extract cost data from crew usage metrics
        if hasattr(result, "token_usage") and result.token_usage:
            usage = result.token_usage
            cost_tracker.record_usage(
                agent_role="crew_aggregate",
                task_description="Full Crew Run",
                prompt_tokens=getattr(usage, "prompt_tokens", 0) or 0,
                completion_tokens=getattr(usage, "completion_tokens", 0) or 0,
            )

        # ── Validate with Guardrails ───────────────────────────────
        print("\n🛡️  Running output guardrails...")
        guardrail_results = {}
        for name, output in task_outputs.items():
            results = guardrails.validate(output)
            guardrail_results[name] = {
                "passed": OutputGuardrails.all_passed(results),
                "details": [
                    {"rule": r.rule_name, "passed": r.passed, "message": r.message}
                    for r in results
                ],
            }
            print(f"\n  📋 {name}:")
            print(OutputGuardrails.format_results(results))

        # ── Export Reports ─────────────────────────────────────────
        print("\n📁 Exporting reports...")
        for name, output in task_outputs.items():
            exporter.add_section(name, output)

        cost_summary = cost_tracker.get_summary()
        analytics_report = analytics.get_report()

        exporter.set_metadata(
            cost_summary=cost_summary,
            analytics=analytics_report,
        )

        md_path = exporter.export_markdown()
        pdf_path = exporter.export_pdf()
        print(f"  ✅ Markdown: {md_path}")
        if pdf_path:
            print(f"  ✅ PDF: {pdf_path}")

        # ── Persist to History ─────────────────────────────────────
        history.complete_run(
            run_id=run_record.run_id,
            task_outputs=task_outputs,
            cost_summary=cost_summary,
            performance_report=analytics_report,
            duration_seconds=round(duration, 2),
        )

        # ── Print Summaries ────────────────────────────────────────
        print("\n" + cost_tracker.format_summary())
        print("\n" + analytics.format_report())

        print("\n" + "=" * 60)
        print("✅ STARTUPFORGE AI — Crew Complete!")
        print(f"⏱  Duration: {duration:.1f}s")
        print(f"🆔 Run ID: {run_record.run_id}")
        print("=" * 60 + "\n")

        return {
            "run_id": run_record.run_id,
            "status": "completed",
            "startup_idea": startup_idea,
            "duration_seconds": round(duration, 2),
            "raw_result": str(result),
            "task_outputs": task_outputs,
            "cost_summary": cost_summary,
            "analytics": analytics_report,
            "guardrails": guardrail_results,
            "exports": {"markdown": md_path, "pdf": pdf_path},
        }

    except Exception as e:
        duration = time.time() - start_time
        error_msg = str(e)

        # Record failure
        history.fail_run(run_record.run_id, error_msg)

        for name in task_names:
            analytics.end_task(name, success=False, error_message=error_msg)

        print(f"\n❌ Crew execution failed: {error_msg}")
        print(f"🆔 Run ID: {run_record.run_id}")

        return {
            "run_id": run_record.run_id,
            "status": "failed",
            "startup_idea": startup_idea,
            "duration_seconds": round(duration, 2),
            "error": error_msg,
            "cost_summary": cost_tracker.get_summary(),
            "analytics": analytics.get_report(),
        }
