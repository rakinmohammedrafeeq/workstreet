"""LangChain tool for Adzuna Jobs API integration."""

import httpx
from langchain_core.tools import tool

from ..config import config


@tool
def search_jobs(
    role: str, location: str, country: str, max_results: int = 50, max_days_old: int = 30
) -> list[dict]:
    """Search for job postings using the Adzuna Jobs API.

    Use this tool to find current job market data for a specific role and location.
    The tool returns structured job posting data including title, employer, location,
    description, and salary information when available.

    Args:
        role: Job title or role to search for (e.g., "Data Scientist", "Software Engineer")
        location: Geographic location to search in (e.g., "London", "New York", "Remote")
        country: Two-letter country code (e.g., "gb" for UK, "us" for USA, "in" for India)
        max_results: Maximum number of results to return (default: 50, max: 50)
        max_days_old: Maximum posting age in days.

    Returns:
        List of job posting dictionaries with fields:
        - id: Unique posting identifier
        - title: Job title
        - company: Employer/company name
        - location: Job location
        - description: Full job description
        - created: Posting creation date
        - salary_min: Minimum salary (if available)
        - salary_max: Maximum salary (if available)
        - salary_is_predicted: Whether salary is estimated vs disclosed
        - redirect_url: URL to full posting

    Example:
        >>> search_jobs("Data Scientist", "London", "gb", 50)
        [{"id": "12345", "title": "Senior Data Scientist", ...}, ...]
    """
    # Validate configuration
    if not config.ADZUNA_APP_ID or not config.ADZUNA_APP_KEY:
        return []

    # Limit max_results to API constraints
    max_results = max(1, min(max_results, config.MAX_POSTINGS_PER_SEARCH, 50))

    # Build API endpoint
    base_url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"

    # Query parameters
    params = {
        "app_id": config.ADZUNA_APP_ID,
        "app_key": config.ADZUNA_APP_KEY,
        "results_per_page": max_results,
        "what": role,
        "where": location,
        "max_days_old": max(1, min(max_days_old, 90)),
        "content-type": "application/json",
    }

    try:
        # Make API request with timeout
        with httpx.Client(timeout=30.0) as client:
            response = client.get(base_url, params=params)
            response.raise_for_status()

            data = response.json()
            results = data.get("results", [])

            # Transform to simplified structure
            postings = []
            for result in results:
                posting = {
                    "id": result.get("id", ""),
                    "title": result.get("title", ""),
                    "company": result.get("company", {}).get("display_name", "Unknown"),
                    "location": result.get("location", {}).get("display_name", ""),
                    "description": result.get("description", ""),
                    "created": result.get("created", ""),
                    "salary_min": result.get("salary_min"),
                    "salary_max": result.get("salary_max"),
                    "salary_is_predicted": result.get("salary_is_predicted", False),
                    "redirect_url": result.get("redirect_url", ""),
                    "category": result.get("category", {}).get("label", ""),
                    "contract_type": result.get("contract_type", ""),
                }
                postings.append(posting)

            return postings

    except httpx.HTTPStatusError:
        # HTTP error (4xx, 5xx)
        return []
    except httpx.RequestError:
        # Network error
        return []
    except Exception:
        # Other errors (parsing, etc.)
        return []
