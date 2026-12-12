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
    all_titles = (
        [canonical_role] + title_variants if title_variants else [canonical_role]
    )

    # Collect all raw postings from multiple searches
    all_raw_postings = []
    seen_ids = set()

    for title in all_titles:
        try:
            # Create a prompt for the model
            prompt = f"""Search for job postings for the role "{title}" in {location}, {country}.
Use the search_jobs tool with these parameters:
- role: {title}
- location: {location}
- country: {country}
- max_results: {max_results}

Execute the search and return the results."""

            # Invoke with tool calling
            response = llm_with_tools.invoke(prompt)

            # Check if tool was called
            if hasattr(response, "tool_calls") and response.tool_calls:
                # Tool was invoked - results should be in the response
                # For direct tool calling, we'll invoke the tool directly
                results = search_jobs.invoke(
                    {
                        "role": title,
                        "location": location,
                        "country": country,
                        "max_results": max_results,
                    }
                )

                # Add results, avoiding duplicates by ID
                for posting in results:
                    posting_id = posting.get("id", "")
                    if posting_id and posting_id not in seen_ids:
                        seen_ids.add(posting_id)
                        # Add country to raw posting
                        posting["country"] = country
                        all_raw_postings.append(posting)

        except Exception as e:
            # Log error but continue with other searches
            warnings = state.get("warnings", [])
            warnings.append(f"Search failed for '{title}': {e!s}")

    # Normalize all postings
    normalized_postings = []
    for raw in all_raw_postings:
        try:
            normalized = normalize_posting(raw)
            normalized_postings.append(normalized)
        except Exception:
            # Skip invalid postings and continue
            pass

    # Deduplicate
    unique_postings, duplicate_count = deduplicate_postings(normalized_postings)

    return {
        "raw_postings": all_raw_postings,
        "unique_postings": [p.model_dump() for p in unique_postings],
        "posting_ids": {p.posting_id for p in unique_postings},
        "duplicate_count": duplicate_count,
        "irrelevant_count": 0,  # Relevance filtering not yet implemented
    }
