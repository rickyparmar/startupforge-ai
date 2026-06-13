"""Pitch Deck Task.

Generates slide-by-slide investor pitch deck content covering
problem, solution, market, product, traction, team, and the ask.
"""

from crewai import Agent, Task


def create_pitch_deck_task(
    ceo_agent: Agent,
    developer_agent: Agent,
    startup_idea: str,
) -> Task:
    """Create the investor pitch deck task.

    Args:
        ceo_agent: The CEO agent for strategic narrative.
        developer_agent: The developer agent for technical credibility.
        startup_idea: The user's startup idea description.

    Returns:
        A configured CrewAI Task instance.
    """
    return Task(
        description=(
            f"Create investor pitch deck content for the following startup idea:\n\n"
            f"'{startup_idea}'\n\n"
            f"Use the market research AND business plan from previous tasks.  "
            f"Structure the pitch deck as individual slides:\n\n"
            f"**Slide 1: Title Slide** — Startup name suggestion, tagline, and "
            f"one-sentence description.\n"
            f"**Slide 2: Problem** — The pain point with a compelling hook and "
            f"data-backed evidence.\n"
            f"**Slide 3: Solution** — How the product solves the problem.  Keep it "
            f"visual-friendly (bullet points, not paragraphs).\n"
            f"**Slide 4: Market Opportunity** — TAM/SAM/SOM with a visual breakdown.\n"
            f"**Slide 5: Product** — Key features, differentiators, and screenshots "
            f"description (what the UI would look like).\n"
            f"**Slide 6: Business Model** — Revenue streams and pricing tiers.\n"
            f"**Slide 7: Traction / Roadmap** — If pre-launch, show the roadmap with "
            f"milestones.  If post-launch, show metrics.\n"
            f"**Slide 8: Competition** — Competitive positioning matrix (what you do "
            f"better vs. alternatives).\n"
            f"**Slide 9: Team** — Ideal founding team composition and why they win.\n"
            f"**Slide 10: Financials** — Key financial highlights from the business plan.\n"
            f"**Slide 11: The Ask** — Funding amount, use of proceeds, and expected "
            f"milestones the funding will unlock.\n"
            f"**Slide 12: Contact / Appendix** — Contact info placeholder and "
            f"appendix items.\n"
        ),
        expected_output=(
            "Pitch deck content structured as 12 clearly labelled slides in Markdown "
            "format.  Each slide should have a title, 3-6 bullet points, and speaker "
            "notes (50-100 words per slide).  The narrative should flow logically and "
            "build a compelling investment case.  Use concrete numbers from the "
            "business plan — no placeholders."
        ),
        agent=ceo_agent,
        context=[],  # Will be set to [market_research_task, business_plan_task]
        output_file="data/exports/pitch_deck.md",
    )
