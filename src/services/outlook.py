"""Hiring outlook assessment service."""

from ..schemas import HiringOutlook


def assess_outlook(
    posting_count: int, skill_diversity: int, search_attempts: int
) -> tuple[HiringOutlook, str]:
    """Assess hiring outlook based on demand and skill requirements.

    Outlook rules:
    - Hard to Fill: 60+ postings AND 15+ unique skills
    - Competitive: 25+ postings OR 10+ unique skills
    - Favourable: Otherwise

    Args:
        posting_count: Number of unique job postings
        skill_diversity: Number of unique skills in top skills
        search_attempts: Number of search attempts made

    Returns:
        Tuple of (HiringOutlook, reasoning_string)
    """
    # Hard to Fill
    if posting_count >= 60 and skill_diversity >= 15:
        return (
            HiringOutlook.HARD_TO_FILL,
            f"High demand ({posting_count} postings) with diverse skill requirements ({skill_diversity} skills)",
        )

    # Competitive
    if posting_count >= 25:
        return (
            HiringOutlook.COMPETITIVE,
            f"Competitive market with {posting_count} active postings",
        )

    if skill_diversity >= 10:
        return (
            HiringOutlook.COMPETITIVE,
            f"Competitive market requiring diverse skills ({skill_diversity} skills)",
        )

    # Favourable
    if posting_count < 10:
        reason = (
            f"Favourable market with limited competition ({posting_count} postings)"
        )
    else:
        reason = f"Favourable market with moderate demand ({posting_count} postings)"

    return (HiringOutlook.FAVOURABLE, reason)
