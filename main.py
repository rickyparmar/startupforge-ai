"""StartupForge AI — CLI Entry Point.

Run the full crew from the command line:
    python main.py "Your startup idea here"
    python main.py  (will prompt for input)
"""

from __future__ import annotations

import sys

# Force UTF-8 encoding for stdout and stderr to prevent UnicodeEncodeError on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from crew import run_crew


def main() -> None:
    """Main entry point for CLI execution."""
    # Get startup idea from CLI args or prompt
    if len(sys.argv) > 1:
        startup_idea = " ".join(sys.argv[1:])
    else:
        print("\n🚀 StartupForge AI — Multi-Agent Startup Strategy Generator")
        print("━" * 55)
        startup_idea = input("\n📝 Enter your startup idea: ").strip()

    if not startup_idea:
        print("❌ No startup idea provided. Exiting.")
        sys.exit(1)

    # Run the crew
    result = run_crew(startup_idea, verbose=True)

    # Print final status
    if result["status"] == "completed":
        print("\n🎉 Your startup strategy is ready!")
        print(f"📄 Full report: {result['exports']['markdown']}")
        if result["exports"].get("pdf"):
            print(f"📑 PDF report: {result['exports']['pdf']}")
        print(f"💰 Total cost: ${result['cost_summary'].get('total_estimated_cost_usd', 0):.4f}")
    else:
        print(f"\n💥 Execution failed: {result.get('error', 'Unknown error')}")
        sys.exit(1)


if __name__ == "__main__":
    main()
