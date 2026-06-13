"""Verification script for StartupForge AI custom features.

Run this script to verify imports and validate all custom features.
"""

from __future__ import annotations

import os
import sys
import shutil
from pathlib import Path

# Force UTF-8 encoding for stdout and stderr to prevent UnicodeEncodeError on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from features.cost_tracker import CostTracker
from features.performance_analytics import PerformanceAnalytics
from features.execution_history import ExecutionHistory
from features.export_report import ReportExporter
from features.guardrails import OutputGuardrails
from crew import build_crew


def test_cost_tracker() -> None:
    print("🧪 Testing CostTracker...")
    tracker = CostTracker(model_name="gpt-4o-mini")
    
    # Test manual usage recording
    tracker.record_usage("CEO", "Task 1", 1000, 500)
    tracker.record_usage("Finance", "Task 2", 2000, 1000)
    
    summary = tracker.get_summary()
    assert summary["total_tokens"] == 4500
    assert summary["total_llm_calls"] == 2
    assert summary["total_prompt_tokens"] == 3000
    assert summary["total_completion_tokens"] == 1500
    
    # Calculate expected cost
    # input = 0.00015 / 1000 -> 3000 * 0.00015 / 1000 = 0.00045
    # output = 0.0006 / 1000 -> 1500 * 0.0006 / 1000 = 0.0009
    # total = 0.00135
    assert abs(summary["total_estimated_cost_usd"] - 0.0014) < 0.0001
    
    formatted = tracker.format_summary()
    assert "COST TRACKER SUMMARY" in formatted
    assert "CEO" in formatted
    assert "Finance" in formatted
    print("✅ CostTracker works perfectly!")


def test_performance_analytics() -> None:
    print("🧪 Testing PerformanceAnalytics...")
    analytics = PerformanceAnalytics()
    
    # Test task timings
    analytics.start_task("Market Analysis", "CEO")
    import time
    time.sleep(0.1)
    analytics.end_task(
        "Market Analysis",
        output=(
            "## Market Analysis\n"
            "The market has 15% CAGR, total addressable market is $1.2B. "
            "Our key growth drivers are technology and customer acquisition.\n"
            "- Competitor A has 30% share.\n"
            "- Competitor B has 20% share.\n"
            "This project is highly profitable with high revenue growth potential."
        ),
        success=True
    )
    
    report = analytics.get_report()
    assert report["tasks_completed"] == 1
    assert report["success_rate_percent"] == 100.0
    assert report["avg_quality_score"] > 50.0  # contains numbers, format, specificity
    assert report["bottleneck"]["task"] == "Market Analysis"
    
    formatted = analytics.format_report()
    assert "PERFORMANCE ANALYTICS" in formatted
    assert "Market Analysis" in formatted
    print("✅ PerformanceAnalytics works perfectly!")


def test_execution_history() -> None:
    print("🧪 Testing ExecutionHistory...")
    test_dir = "data/test_history"
    history = ExecutionHistory(history_dir=test_dir)
    
    # Create run
    record = history.create_run("Autonomous Drone Delivery")
    assert record.status == "running"
    assert record.startup_idea == "Autonomous Drone Delivery"
    
    # Complete run
    history.complete_run(
        run_id=record.run_id,
        task_outputs={"Market Research": "Dummy Output"},
        cost_summary={"total_tokens": 500, "total_estimated_cost_usd": 0.01},
        performance_report={"success_rate_percent": 100},
        duration_seconds=5.5
    )
    
    # Load run
    loaded = history.load_run(record.run_id)
    assert loaded is not None
    assert loaded.status == "completed"
    assert loaded.duration_seconds == 5.5
    assert loaded.task_outputs["Market Research"] == "Dummy Output"
    
    # List runs
    runs = history.list_runs()
    assert len(runs) >= 1
    assert runs[0]["run_id"] == record.run_id
    
    # Clean up test history
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
        
    print("✅ ExecutionHistory works perfectly!")


def test_report_exporter() -> None:
    print("🧪 Testing ReportExporter...")
    exporter = ReportExporter(startup_idea="Test Startup")
    exporter.add_section("Market Research", "This is the market research output.")
    exporter.add_section("Business Plan", "This is the business plan output.")
    exporter.set_metadata(
        cost_summary={"model": "gpt-4o-mini", "total_tokens": 1000},
        analytics={"total_execution_time_seconds": 15}
    )
    
    test_exports_dir = Path("data/test_exports")
    test_exports_dir.mkdir(parents=True, exist_ok=True)
    
    md_file = test_exports_dir / "report.md"
    pdf_file = test_exports_dir / "report.pdf"
    
    exporter.export_markdown(str(md_file))
    assert md_file.exists()
    
    exporter.export_pdf(str(pdf_file))
    assert pdf_file.exists()
    
    # Clean up test exports
    if test_exports_dir.exists():
        shutil.rmtree(test_exports_dir.parent / "test_exports")
        
    print("✅ ReportExporter works perfectly!")


def test_output_guardrails() -> None:
    print("🧪 Testing OutputGuardrails...")
    guardrails = OutputGuardrails()
    guardrails.add_min_length_check(50)
    guardrails.add_required_sections(["competitors", "revenue"])
    guardrails.add_no_placeholder_check()
    guardrails.add_number_density_check(min_numbers=2)
    
    # Mock text that fails placeholder & length
    bad_text = "TODO: Write something here about our startup. We have no numbers."
    results = guardrails.validate(bad_text)
    assert not OutputGuardrails.all_passed(results)
    
    # Mock text that passes
    good_text = (
        "## Competitors\n"
        "Our primary competitors are Company X and Company Y.\n"
        "## Revenue Model\n"
        "We project a revenue of $2.5M in year 1 with 25% growth."
    )
    results_good = guardrails.validate(good_text)
    assert OutputGuardrails.all_passed(results_good)
    
    formatted = OutputGuardrails.format_results(results_good)
    assert "ALL CHECKS PASSED" in formatted
    print("✅ OutputGuardrails works perfectly!")


def test_crew_build() -> None:
    print("🧪 Testing Crew Build...")
    components = build_crew("Test Startup Idea")
    assert components["crew"] is not None
    assert len(components["agents"]) == 4
    assert len(components["tasks"]) == 3
    print("✅ Crew Build works perfectly!")


if __name__ == "__main__":
    print("🚀 Starting StartupForge AI Custom Features Verification...\n")
    try:
        test_cost_tracker()
        test_performance_analytics()
        test_execution_history()
        test_report_exporter()
        test_output_guardrails()
        test_crew_build()
        print("\n🎉 ALL CUSTOM FEATURES VERIFIED SUCCESSFULLY!")
    except Exception as e:
        print(f"\n❌ Verification failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
