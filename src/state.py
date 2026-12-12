"""Typed graph state definition for workstreet agent."""

from typing import Annotated, Any, TypedDict

from langgraph.graph import add_messages


class GraphState(TypedDict):
    """Typed state for the market research workflow.

    This state is maintained across all graph nodes and supports
    checkpointing for human-in-the-loop interrupts.
    """

    # Input and request understanding
    original_request: str  # Raw user input
    canonical_role: str  # Extracted job title
    location: str  # Target geographic market
    country: str  # Country code for API
    seniority: str  # Seniority level if specified
    employment_type: str  # Full-time, part-time, contract, etc.
    currency: str  # Preferred currency for salary reporting

    # Clarification flow
    is_ambiguous: bool  # Whether clarification is needed
    clarification_questions: list[str]  # Questions to ask user
    clarification_answers: dict[str, str]  # User's responses
    assumptions: list[str]  # Recorded assumptions when details missing

    # Search planning
    search_plan: dict[str, Any]  # Structured search strategy
    search_plan_approved: bool  # Whether user approved the plan
    title_variants: list[str]  # Alternative job titles to search
    date_range_days: int  # How far back to search
    target_posting_count: int  # Desired number of postings

    # Search execution
    search_attempt: int  # Current search broadening attempt (0-based)
    max_retries: int  # Maximum allowed retries

    # Retrieved data
    raw_postings: list[dict[str, Any]]  # All fetched postings
    duplicate_count: int  # Number of duplicates removed
    irrelevant_count: int  # Number filtered as irrelevant
    unique_postings: list[dict[str, Any]]  # Deduplicated relevant postings
    posting_ids: set[str]  # IDs of all unique postings (for dedup)

    # Analysis results
    batch_results: list[dict[str, Any]]  # Results from each batch analysis
    analyzed_posting_count: int  # Successfully analyzed postings
    failed_batch_count: int  # Failed batches

    # Market insights
    demand_metrics: dict[str, Any]  # Posting volume, employers, etc.
    salary_stats: dict[str, Any]  # Compensation analysis
    skills_data: dict[str, Any]  # Skill frequencies

    # Final output
    market_brief: dict[str, Any]  # Pydantic-validated final report
    confidence_level: str  # Overall: High, Medium, Low
    hiring_outlook: str  # Favourable, Competitive, Hard to Fill

    # Metadata and diagnostics
    warnings: list[str]  # Non-fatal issues
    api_errors: list[str]  # API failures
    collection_timestamp: str  # When data was collected
    thread_id: str  # Unique thread identifier


# Type annotation for messages reducer
MessagesState = Annotated[list[dict[str, Any]], add_messages]
