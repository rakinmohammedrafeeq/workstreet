"""Salary analysis and compensation statistics service."""

import statistics

from ..schemas import NormalizedPosting


def analyze_salaries(
    postings: list[NormalizedPosting], target_currency: str = "USD"
) -> dict:
    """Analyze salary data and compute compensation statistics.

    Normalizes all salaries to annual amounts, filters out predicted salaries,
    and computes descriptive statistics.

    Args:
        postings: List of normalized postings
        target_currency: Target currency for reporting (default: USD)

    Returns:
        Dictionary with:
        - median: Median annual salary
        - p25: 25th percentile
        - p75: 75th percentile
        - count: Number of postings with disclosed salaries
        - disclosure_percent: Percentage of postings with salary data
        - currency: Target currency
    """
    if not postings:
        return {
            "median": None,
            "p25": None,
            "p75": None,
            "count": 0,
            "disclosure_percent": 0.0,
            "currency": target_currency,
        }

    annual_salaries = []

    for posting in postings:
        # Skip predicted salaries
        if posting.is_predicted_salary:
            continue

        # Skip if no salary data
        if posting.salary_min is None and posting.salary_max is None:
            continue

        # Calculate midpoint salary
        if posting.salary_min is not None and posting.salary_max is not None:
            midpoint = (posting.salary_min + posting.salary_max) / 2
        elif posting.salary_min is not None:
            midpoint = posting.salary_min
        else:
            midpoint = posting.salary_max

        # Normalize to annual
        period = posting.salary_period or "annual"
        if period == "monthly":
            annual = midpoint * 12
        elif period == "hourly":
            annual = midpoint * 2080  # Standard 40 hrs/week * 52 weeks
        else:  # annual or unknown (assume annual)
            annual = midpoint

        annual_salaries.append(annual)

    # Compute statistics
    count = len(annual_salaries)
    disclosure_percent = (count / len(postings)) * 100 if postings else 0.0

    if count == 0:
        return {
            "median": None,
            "p25": None,
            "p75": None,
            "count": 0,
            "disclosure_percent": disclosure_percent,
            "currency": target_currency,
        }

    if count == 1:
        # Single data point
        return {
            "median": annual_salaries[0],
            "p25": annual_salaries[0],
            "p75": annual_salaries[0],
            "count": count,
            "disclosure_percent": disclosure_percent,
            "currency": target_currency,
        }

    # Multiple data points - compute statistics
    median = statistics.median(annual_salaries)

    # Compute quartiles using statistics.quantiles
    # quantiles(data, n=4) returns 3 cut points (Q1, Q2, Q3)
    if count >= 4:
        quantiles = statistics.quantiles(annual_salaries, n=4)
        p25 = quantiles[0]  # Q1
        p75 = quantiles[2]  # Q3
    else:
        # Too few points for reliable quartiles
        sorted_salaries = sorted(annual_salaries)
        p25 = sorted_salaries[0]
        p75 = sorted_salaries[-1]

    return {
        "median": round(median, 2),
        "p25": round(p25, 2),
        "p75": round(p75, 2),
        "count": count,
        "disclosure_percent": round(disclosure_percent, 1),
        "currency": target_currency,
    }
