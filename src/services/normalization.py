"""Job posting normalization service."""

from ..schemas import NormalizedPosting


def normalize_posting(raw: dict) -> NormalizedPosting:
    """Normalize a raw Adzuna job posting to NormalizedPosting schema.

    Maps Adzuna API fields to the standardized NormalizedPosting structure,
    handling missing fields with appropriate defaults.

    Args:
        raw: Raw posting dictionary from Adzuna API

    Returns:
        Validated NormalizedPosting instance
    """
    # Extract salary information
    salary_min = raw.get("salary_min")
    salary_max = raw.get("salary_max")
    is_predicted = raw.get("salary_is_predicted", False)

    # Determine salary currency (Adzuna typically uses local currency)
    # This is a simplified mapping - in production, would use more robust detection
    salary_currency = None
    if salary_min is not None or salary_max is not None:
        # Default to USD, but could be enhanced with country-to-currency mapping
        salary_currency = "USD"

    # Determine salary period (Adzuna typically provides annual salaries)
    salary_period = None
    if salary_min is not None or salary_max is not None:
        salary_period = "annual"

    # Map contract type to employment type
    contract_type = raw.get("contract_type", "").lower()
    employment_type = "unknown"
    if "full" in contract_type or "permanent" in contract_type:
        employment_type = "full_time"
    elif "part" in contract_type:
        employment_type = "part_time"
    elif "contract" in contract_type:
        employment_type = "contract"
    elif "temporary" in contract_type or "temp" in contract_type:
        employment_type = "temporary"

    # Extract location details
    location_data = raw.get("location", {})
    if isinstance(location_data, dict):
        location = location_data.get("display_name", "Unknown")
    else:
        location = str(location_data) if location_data else "Unknown"

    # Extract company details
    company_data = raw.get("company", {})
    if isinstance(company_data, dict):
        employer = company_data.get("display_name", "Unknown")
    else:
        employer = str(company_data) if company_data else "Unknown"

    # Build normalized posting
    return NormalizedPosting(
        posting_id=str(raw.get("id", "")),
        title=raw.get("title", ""),
        employer=employer,
        location=location,
        country=raw.get("country", ""),
        posting_date=raw.get("created"),
        description=raw.get("description", ""),
        salary_min=salary_min,
        salary_max=salary_max,
        salary_currency=salary_currency,
        salary_period=salary_period,
        is_predicted_salary=is_predicted,
        employment_type=employment_type,
        source_url=raw.get("redirect_url"),
        is_relevant=True,  # Initial assumption, can be filtered later
    )
