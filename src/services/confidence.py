"""Confidence assessment service for market research quality."""

from ..schemas import ConfidenceLevel


def assess_confidence(
    posting_count: int, salary_coverage: float, search_attempts: int
) -> tuple[ConfidenceLevel, str]:
    """Assess confidence level in market research results.

    Confidence rules:
    - High: 50+ postings AND 30%+ salary coverage
    - Medium: 20+ postings OR (10+ postings AND 50%+ salary coverage)
    - Low: Otherwise

    Args:
        posting_count: Number of unique postings analyzed
        salary_coverage: Percentage of postings with disclosed salaries (0-1 or 0-100)
        search_attempts: Number of search attempts made

    Returns:
        Tuple of (ConfidenceLevel, reasoning_string)
    """
    # Normalize salary_coverage to 0-1 range if needed
    if salary_coverage > 1.0:
        salary_coverage = salary_coverage / 100.0

    # High confidence
    if posting_count >= 50 and salary_coverage >= 0.3:
        return (
            ConfidenceLevel.HIGH,
            f"High confidence: {posting_count} postings with {salary_coverage * 100:.0f}% salary disclosure",
        )

    # Medium confidence
    if posting_count >= 20:
        return (
            ConfidenceLevel.MEDIUM,
            f"Medium confidence: {posting_count} postings analyzed",
        )

    if posting_count >= 10 and salary_coverage >= 0.5:
        return (
            ConfidenceLevel.MEDIUM,
            f"Medium confidence: {posting_count} postings with strong salary coverage ({salary_coverage * 100:.0f}%)",
        )

    # Low confidence
    if posting_count < 10:
        reason = f"Low confidence: only {posting_count} postings found"
    else:
        reason = f"Low confidence: {posting_count} postings with limited salary data ({salary_coverage * 100:.0f}%)"

    if search_attempts > 1:
        reason += f" after {search_attempts} search attempts"

    return (ConfidenceLevel.LOW, reason)
