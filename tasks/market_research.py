"""Market Research Task.

Performs deep market analysis including TAM/SAM/SOM sizing,
competitor mapping, industry trends, and customer segment
identification.
"""

from crewai import Agent, Task


def create_market_research_task(
    ceo_agent: Agent,
    marketing_agent: Agent,
    startup_idea: str,
) -> Task:
    """Create the market research task.

    Args:
        ceo_agent: The CEO agent who will lead the research.
        marketing_agent: The marketing agent providing channel insights.
        startup_idea: The user's startup idea description.

    Returns:
        A configured CrewAI Task instance.
    """
    return Task(
        description=(
            f"Conduct comprehensive market research for the following startup idea:\n\n"
            f"'{startup_idea}'\n\n"
            f"Your research MUST cover the following sections:\n\n"
            f"1. **Executive Summary** — One-paragraph overview of the market opportunity.\n"
            f"2. **Market Sizing** — Calculate TAM (Total Addressable Market), SAM "
            f"(Serviceable Addressable Market), and SOM (Serviceable Obtainable Market) "
            f"with sources and methodology.\n"
            f"3. **Industry Trends** — Identify 5-7 major trends shaping this market "
            f"in 2025-2027.\n"
            f"4. **Competitor Analysis** — Map at least 5 direct and 3 indirect "
            f"competitors with their strengths, weaknesses, funding, and market share.\n"
            f"5. **Target Customer Segments** — Define 3-4 ideal customer personas with "
            f"demographics, pain points, willingness to pay, and acquisition channels.\n"
            f"6. **Regulatory Landscape** — Key regulations and compliance requirements.\n"
            f"7. **Key Risks & Opportunities** — Top 5 risks and top 5 opportunities.\n"
        ),
        expected_output=(
            "A structured market research report in Markdown format with all 7 sections "
            "fully completed.  Each section should be 200-400 words.  Include specific "
            "numbers, percentages, and cited sources wherever possible.  The report should "
            "be actionable and serve as the foundation for the business plan."
        ),
        agent=ceo_agent,
        output_file="data/exports/market_research.md",
    )
