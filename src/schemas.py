"""Pydantic schemas for structured LLM outputs."""

from enum import Enum

from pydantic import BaseModel, Field

# Enums for constrained values


class ConfidenceLevel(str, Enum):
    """Evidence quality confidence."""

    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class HiringOutlook(str, Enum):
    """Directional hiring difficulty assessment."""

    FAVOURABLE = "Favourable"
    COMPETITIVE = "Competitive"
    HARD_TO_FILL = "Hard to fill"


class EmploymentType(str, Enum):
    """Employment arrangement."""

    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    TEMPORARY = "temporary"
    UNKNOWN = "unknown"


# Request understanding schemas


class ClarityAssessment(BaseModel):
    """Assessment of whether a hiring request is clear or needs clarification."""

    is_clear: bool = Field(description="Whether the request is clear enough to proceed")
    missing_information: list[str] = Field(
        default_factory=list, description="List of critical missing details"
    )
    questions: list[str] = Field(
        default_factory=list,
        description="Targeted questions to ask (1-3 questions max)",
    )


class SearchPlan(BaseModel):
    """Structured plan for job market research."""

    canonical_title: str = Field(description="Primary job title to search")
    title_variants: list[str] = Field(
        default_factory=list, description="Alternative job titles (2-4 variants)"
    )
    location: str = Field(description="Geographic target")
    country_code: str = Field(
        description="Two-letter country code (e.g., 'gb', 'us', 'in')"
    )
    date_range_days: int = Field(default=30, description="How many days back to search")
    target_count: int = Field(
        default=100, description="Target number of postings to collect"
    )
    seniority: str | None = Field(
        default=None, description="Seniority level if specified"
    )
    employment_type: str = Field(
        default="full_time", description="Employment type filter"
    )
    currency: str = Field(
        default="USD", description="Preferred currency for salary reporting"
    )
    assumptions: list[str] = Field(
        default_factory=list, description="Assumptions made when details unclear"
    )


# Job posting schema


class NormalizedPosting(BaseModel):
    """Normalized job posting structure."""

    posting_id: str = Field(description="Unique identifier")
    title: str
    employer: str
    location: str
    country: str
    posting_date: str | None = None
    description: str

    # Salary information
    salary_min: float | None = None
    salary_max: float | None = None
    salary_currency: str | None = None
    salary_period: str | None = None  # annual, monthly, hourly
    is_predicted_salary: bool = Field(
        default=False,
        description="Whether salary is provider-estimated vs employer-disclosed",
    )

    # Metadata
    employment_type: str = Field(default="unknown")
    source_url: str | None = None
    is_relevant: bool = Field(
        default=True, description="Whether posting is relevant to the search"
    )


# Analysis schemas


class BatchSkillExtraction(BaseModel):
    """Skill extraction from a batch of postings."""

    posting_id: str
    skills: list[str] = Field(
        default_factory=list, description="Distinct skills/technologies mentioned"
    )


class BatchAnalysisResult(BaseModel):
    """Analysis results for one batch of postings."""

    batch_id: int
    postings_analyzed: int
    skill_extractions: list[BatchSkillExtraction]
    notes: str | None = None


class SkillFrequency(BaseModel):
    """Aggregated skill frequency."""

    skill: str
    count: int = Field(description="Number of postings mentioning this skill")
    percentage: float = Field(description="Percentage of analyzed postings")
    supporting_posting_ids: list[str] = Field(default_factory=list)


# Market brief schemas


class Insight(BaseModel):
    """An evidence-backed market insight."""

    finding: str = Field(description="The insight or observation")
    confidence: ConfidenceLevel
    supporting_count: int = Field(description="Number of postings supporting this")
    evidence_ids: list[str] = Field(
        default_factory=list, description="Posting IDs supporting this insight"
    )
    limitations: str | None = Field(
        default=None, description="Data quality or coverage limitations"
    )


class Recommendation(BaseModel):
    """Actionable hiring recommendation."""

    suggested_title: str = Field(description="Recommended job title")
    salary_band: str | None = Field(
        default=None, description="Suggested salary range if supported by evidence"
    )
    top_skills: list[str] = Field(
        default_factory=list, description="Key skills to emphasize (top 5-7)"
    )


class RunMetadata(BaseModel):
    """Metadata about the research run."""

    original_request: str
    clarification_qa: dict[str, str] = Field(default_factory=dict)
    search_rounds: int
    raw_posting_count: int
    duplicate_count: int
    relevant_posting_count: int
    analyzed_posting_count: int
    salary_coverage_percent: float | None = None
    assumptions: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    api_errors: list[str] = Field(default_factory=list)
    collection_timestamp: str


class MarketBrief(BaseModel):
    """Complete validated market intelligence report."""

    # Summary
    summary: str = Field(
        description="2-3 sentence overview of the market for this role"
    )

    # Insights
    demand_insight: Insight = Field(description="Hiring demand and volume")
    compensation_insight: Insight = Field(description="Salary analysis")
    skills_insight: Insight = Field(description="Required skills")

    # Recommendations
    recommendations: Recommendation

    # Hiring outlook
    hiring_outlook: HiringOutlook
    outlook_reason: str = Field(
        description="One-line explanation of outlook assessment"
    )

    # Run metadata
    metadata: RunMetadata

    # Evidence
    top_employers: list[tuple[str, int]] = Field(
        default_factory=list, description="Top hiring employers with posting counts"
    )
    top_skills: list[SkillFrequency] = Field(
        default_factory=list, description="Most requested skills"
    )
