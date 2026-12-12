"""Reporting node: generate final market brief."""

from datetime import datetime, timezone

from ..schemas import (
    ConfidenceLevel,
    Insight,
    MarketBrief,
    Recommendation,
    RunMetadata,
    SkillFrequency,
)
from ..services import assess_confidence, assess_outlook
from ..state import GraphState


def generate_report(state: GraphState) -> dict:
    """Generate final validated market intelligence report.

    Builds a complete Pydantic MarketBrief with insights, recommendations,
    and confidence assessments.

    Args:
        state: Current graph state with analysis results

    Returns:
        Dict with market_brief, confidence_level, hiring_outlook
    """
    # Extract data from state
    demand_metrics = state.get("demand_metrics", {})
    salary_stats = state.get("salary_stats", {})
    skills_data = state.get("skills_data", {})
    analyzed_count = state.get("analyzed_posting_count", 0)
    unique_count = len(state.get("unique_postings", []))
    duplicate_count = state.get("duplicate_count", 0)
    raw_count = len(state.get("raw_postings", []))
    search_attempts = state.get("search_attempt", 0) + 1

    # Assess confidence
    salary_coverage = salary_stats.get("disclosure_percent", 0.0) / 100.0
    confidence_level, confidence_reason = assess_confidence(
        unique_count, salary_coverage, search_attempts
    )

    # Assess outlook
    skill_diversity = skills_data.get("total_unique_skills", 0)
    hiring_outlook, outlook_reason = assess_outlook(unique_count, skill_diversity, search_attempts)

    postings = state.get("unique_postings", [])
    ids = [str(p["posting_id"]) for p in postings]
    pay_ids = [
        str(p["posting_id"])
        for p in postings
        if not p.get("is_predicted_salary")
        and (p.get("salary_min") is not None or p.get("salary_max") is not None)
    ]
    # Build insights
    # Demand insight
    total_postings = demand_metrics.get("total_postings", 0)
    unique_employers = demand_metrics.get("unique_employers", 0)
    demand_finding = f"Found {total_postings} active job postings from {unique_employers} employers"
    demand_insight = Insight(
        finding=demand_finding,
        confidence=confidence_level,
        supporting_count=total_postings,
        evidence_ids=ids,
        limitations="Data limited to Adzuna API coverage" if total_postings < 50 else None,
    )

    # Compensation insight
    median_salary = salary_stats.get("median")
    p25 = salary_stats.get("p25")
    p75 = salary_stats.get("p75")
    salary_count = salary_stats.get("count", 0)
    currency = salary_stats.get("currency", "USD")

    if median_salary:
        comp_finding = (
            f"Median salary: {currency} {median_salary:,.0f} (range: {p25:,.0f} - {p75:,.0f})"
        )
        comp_confidence = (
            ConfidenceLevel.HIGH
            if salary_count >= 30
            else ConfidenceLevel.MEDIUM
            if salary_count >= 10
            else ConfidenceLevel.LOW
        )
    else:
        comp_finding = "Insufficient salary data disclosed in job postings"
        comp_confidence = ConfidenceLevel.LOW

    compensation_insight = Insight(
        finding=comp_finding,
        confidence=comp_confidence,
        supporting_count=salary_count,
        evidence_ids=pay_ids,
        limitations=f"Only {salary_coverage * 100:.0f}% of postings disclosed salary"
        if salary_coverage < 0.5
        else None,
    )

    # Skills insight
    top_skills_data = skills_data.get("top_skills", [])
    top_skills_objs = [SkillFrequency(**s) for s in top_skills_data[:10]]

    if top_skills_objs:
        top_skill_names = ", ".join([s.skill for s in top_skills_objs[:5]])
        skills_finding = f"Most requested skills: {top_skill_names}"
        skills_confidence = confidence_level
    else:
        skills_finding = "Unable to extract skill requirements"
        skills_confidence = ConfidenceLevel.LOW

    skills_insight = Insight(
        finding=skills_finding,
        confidence=skills_confidence,
        supporting_count=analyzed_count,
        evidence_ids=sorted(
            {ref for skill in top_skills_objs for ref in skill.supporting_posting_ids}
        ),
        limitations="Based on LLM extraction from job descriptions",
    )

    # Build recommendations
    canonical_role = state.get("canonical_role", "")

    if median_salary:
        salary_band = f"{currency} {p25:,.0f} - {p75:,.0f}"
    else:
        salary_band = None

    top_skill_names_list = [s.skill for s in top_skills_objs[:7]]

    recommendations = Recommendation(
        suggested_title=canonical_role,
        salary_band=salary_band,
        top_skills=top_skill_names_list,
    )

    notes = list(state.get("warnings", []))
    if unique_count < 20:
        notes.append(f"Only {unique_count} unique postings. Treat the results as directional.")
    if state.get("failed_batch_count"):
        notes.append("One or more skill batches failed. Skill coverage is incomplete.")
    # Build metadata
    clarification_qa = {}
    if state.get("clarification_answers"):
        clarification_qa = state.get("clarification_answers", {})

    metadata = RunMetadata(
        original_request=state.get("original_request", ""),
        clarification_qa=clarification_qa,
        search_rounds=search_attempts,
        raw_posting_count=raw_count,
        duplicate_count=duplicate_count,
        relevant_posting_count=unique_count,
        analyzed_posting_count=analyzed_count,
        salary_coverage_percent=salary_stats.get("disclosure_percent"),
        assumptions=state.get("assumptions", []),
        warnings=notes,
        api_errors=state.get("api_errors", []),
        collection_timestamp=state.get(
            "collection_timestamp", datetime.now(timezone.utc).isoformat()
        ),
    )

    # Build summary
    summary = f"Analysis of {total_postings} job postings for {canonical_role}. {outlook_reason}. {confidence_reason}."

    # Build top employers list
    top_employers = demand_metrics.get("top_employers", [])

    # Build MarketBrief
    brief = MarketBrief(
        summary=summary,
        demand_insight=demand_insight,
        compensation_insight=compensation_insight,
        skills_insight=skills_insight,
        recommendations=recommendations,
        hiring_outlook=hiring_outlook,
        outlook_reason=outlook_reason,
        metadata=metadata,
        top_employers=top_employers,
        top_skills=top_skills_objs,
    )

    return {
        "warnings": notes,
        "market_brief": brief.model_dump(),
        "confidence_level": confidence_level.value,
        "hiring_outlook": hiring_outlook.value,
    }
