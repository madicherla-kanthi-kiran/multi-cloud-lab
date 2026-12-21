"""Multi-cloud architecture lab: catalog, planner and concept templates."""

from .catalog import CATALOG, CATEGORIES, PROVIDERS, get_service, search
from .planner import Plan, Requirements, build_plan

__version__ = "0.1.0"
__all__ = [
    "CATALOG", "CATEGORIES", "PROVIDERS", "Plan", "Requirements",
    "build_plan", "get_service", "search", "__version__",
]
