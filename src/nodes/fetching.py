"""Fetching node: execute job search using external API."""

from langchain_google_genai import ChatGoogleGenerativeAI

from ..config import config
from ..services import deduplicate_postings, normalize_posting
from ..state import GraphState
from ..tools import search_jobs


def execute_search(state: GraphState) -> dict:
    """Execute job search with current parameters using model-driven tool calling.

    Binds search_jobs tool to LLM and lets the model determine search parameters
    based on the search plan.

    Args:
        state: Current graph state with search parameters

    Returns:
        Dict with raw_postings, unique_postings, duplicate_count
    """
    # Initialize LLM with tool binding
    llm = ChatGoogleGenerativeAI(
        model=config.GEMINI_MODEL,
        google_api_key=config.GOOGLE_API_KEY,
        temperature=0.0,
    )

    # Bind the search_jobs tool
    llm_with_tools = llm.bind_tools([search_jobs])

    # Extract search parameters from state
    canonical_role = state.get("canonical_role", "")
    title_variants = state.get("title_variants", [])
    location = state.get("location", "")
    country = state.get("country", "us")
    max_results = state.get("target_posting_count", 100)

    # Build all titles to search
    all_titles = [canonical_role] + title_variants if title_variants else [canonical_role]

    # Collect all raw postings from multiple searches
    all_raw_postings = list(state.get("raw_postings", []))
    seen_ids = {p["id"] for p in all_raw_postings}
    warnings = list(state.get("warnings", []))
    days = state.get("date_range_days", 30)

    for title in dict.fromkeys(all_titles[:5]):
        try:
            # Create a prompt for the model
            prompt = f"""Search for job postings for the role "{title}" in {location}, {country}.
Use the search_jobs tool with these parameters:
- role: {title}
- location: {location}
- country: {country}
- max_results: {min(max_results, 50)}
- max_days_old: {days}

Execute the search and return the results."""

            # Invoke with tool calling
            response = llm_with_tools.invoke(prompt)

            calls = [c for c in response.tool_calls if c["name"] == search_jobs.name]
            if not calls:
                warnings.append("The model did not request a search for one title.")
                continue
            args = calls[0]["args"]
            # Keep the approved market and date window fixed across title variants.
            results = search_jobs.invoke(
                {
                    "role": str(args.get("role") or title)[:120],
                    "location": location,
                    "country": country,
                    "max_results": min(int(args.get("max_results") or 50), max_results, 50),
                    "max_days_old": days,
                }
            )
            for posting in results:
                posting_id = posting.get("id")
                if posting_id and posting_id not in seen_ids:
                    seen_ids.add(posting_id)
                    all_raw_postings.append({**posting, "country": country})
        except Exception:
            warnings.append("One title search failed. Check provider access and quotas.")

    # Normalize all postings
    normalized_postings = []
    for raw in all_raw_postings:
        try:
            normalized = normalize_posting(raw)
            normalized.salary_currency = {
                "us": "USD",
                "in": "INR",
                "gb": "GBP",
                "ca": "CAD",
                "au": "AUD",
                "de": "EUR",
                "fr": "EUR",
            }.get(country)
            if not normalized.salary_currency:
                normalized.salary_min = normalized.salary_max = None
            normalized_postings.append(normalized)
        except Exception:
            # Skip invalid postings and continue
            pass

    # Deduplicate
    unique_postings, duplicate_count = deduplicate_postings(normalized_postings)

    return {
        "warnings": list(dict.fromkeys(warnings)),
        "currency": next(
            (p.salary_currency for p in unique_postings if p.salary_currency),
            state.get("currency", "USD"),
        ),
        "raw_postings": all_raw_postings,
        "unique_postings": [p.model_dump() for p in unique_postings],
        "posting_ids": {p.posting_id for p in unique_postings},
        "duplicate_count": duplicate_count,
        "irrelevant_count": 0,  # Relevance filtering not yet implemented
    }
