"""Fetching node: execute job search using external API."""

from ..state import GraphState


def execute_search(state: GraphState) -> dict:
    """Execute job search with current parameters.

    Currently a placeholder. Will bind jobs_api tool after it's implemented.

    Args:
        state: Current graph state with search parameters

    Returns:
        Dict with raw_postings list
    """
    # TODO: Tool binding will be completed after jobs_api.py is implemented
    # This will use LangChain tool calling to invoke the Adzuna Jobs API
    # with current title_variants, location, country, date_range_days

    # Placeholder: empty results
    raw_postings = []

    return {
        "raw_postings": raw_postings,
        "posting_ids": set(),
        "unique_postings": [],
        "duplicate_count": 0,
        "irrelevant_count": 0,
    }
