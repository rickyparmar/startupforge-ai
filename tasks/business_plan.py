"""Business Plan Task.

Generates a comprehensive business plan including executive summary,
revenue model, financial projections, team plan, and milestones.
"""

from crewai import Agent, Task


def create_business_plan_task(
    ceo_agent: Agent,
    finance_agent: Agent,
    startup_idea: str,
) -> Task:
    """Create the business plan task.

    Args:
        ceo_agent: The CEO agent for strategic direction.
        finance_agent: The finance agent for financial modeling.
        startup_idea: The user's startup idea description.

    Returns:
        A configured CrewAI Task instance.
    """
    return Task(
        description=(
            f"Create a comprehensive business plan for the following startup idea:\n\n"
            f"'{startup_idea}'\n\n"
            f"Use the market research from the previous task as your foundation.  "
            f"The business plan MUST include:\n\n"
            f"1. **Executive Summary** — Compelling 300-word overview of the business.\n"
            f"2. **Problem Statement** — Clearly define the problem being solved with "
            f"evidence of pain severity.\n"
            f"3. **Solution & Value Proposition** — How the product solves the problem "
            f"and why customers will choose it.\n"
            f"4. **Business Model** — Revenue streams, pricing strategy, and unit "
            f"economics (LTV, CAC, payback period).\n"
            f"5. **Financial Projections** — 3-year P&L forecast with monthly granularity "
            f"for Year 1, quarterly for Years 2-3.  Include revenue, COGS, operating "
            f"expenses, EBITDA, and key assumptions.\n"
            f"6. **Funding Requirements** — How much capital is needed, use of funds "
            f"breakdown, and expected runway.\n"
            f"7. **Go-To-Market Strategy** — Phase 1 (0-6 months), Phase 2 (6-12 months), "
            f"Phase 3 (12-24 months) with specific milestones.\n"
            f"8. **Team Plan** — Key hires needed with roles, timing, and compensation ranges.\n"
            f"9. **Key Milestones & KPIs** — 12-month roadmap with measurable milestones.\n"
            f"10. **Risk Mitigation** — Top risks and specific mitigation strategies.\n"
        ),
        expected_output=(
            "A professional business plan document in Markdown format with all 10 "
            "sections fully completed.  Financial projections should include actual "
            "numbers (not ranges).  The plan should be compelling enough to present "
            "to angel investors or VCs.  Total length: 2000-3000 words."
        ),
        agent=finance_agent,
        context=[],  # Will be set to [market_research_task] at assembly time
        output_file="data/exports/business_plan.md",
    )
