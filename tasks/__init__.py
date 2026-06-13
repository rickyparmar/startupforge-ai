"""StartupForge AI — Tasks Module.

Factory functions that return pre-configured CrewAI tasks for
startup strategy generation.
"""

from tasks.market_research import create_market_research_task
from tasks.business_plan import create_business_plan_task
from tasks.pitch_deck import create_pitch_deck_task

__all__ = [
    "create_market_research_task",
    "create_business_plan_task",
    "create_pitch_deck_task",
]
