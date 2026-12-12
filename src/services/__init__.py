"""Services package for workstreet business logic."""

from .confidence import assess_confidence
from .deduplication import deduplicate_postings
from .exporters import export_json, export_markdown
from .normalization import normalize_posting
from .outlook import assess_outlook
from .salary_analysis import analyze_salaries
from .skills_analysis import aggregate_skills, extract_skills_batch

__all__ = [
    "aggregate_skills",
    "analyze_salaries",
    "assess_confidence",
    "assess_outlook",
    "deduplicate_postings",
    "export_json",
    "export_markdown",
    "extract_skills_batch",
    "normalize_posting",
]
