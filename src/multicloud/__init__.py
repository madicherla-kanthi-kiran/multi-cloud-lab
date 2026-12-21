"""Multi-cloud architecture lab: catalog, planner and concept templates."""

from .catalog import CATALOG, CATEGORIES, PROVIDERS, get_service, search
from .free_tier import free_tier_report, note_for, report_markdown
from .planner import Plan, Requirements, build_plan

__version__ = "0.1.0"
__all__ = [
    "CATALOG", "CATEGORIES", "PROVIDERS", "Plan", "Requirements",
    "build_plan", "free_tier_report", "get_service", "note_for",
    "report_markdown", "search", "__version__",
]
