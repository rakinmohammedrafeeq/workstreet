"""Planning node: generate search strategy and title variants."""

from langchain_google_genai import ChatGoogleGenerativeAI

from ..config import config
from ..schemas import SearchPlan
from ..state import GraphState


def plan_search(state: GraphState) -> dict:
    """Generate a structured search plan with title variants.

    Uses LLM to:
    - Generate 2-4 alternative job title variants
    - Determine appropriate country code
    - Set initial date range (default 30 days)
    - Record any assumptions made

    Args:
        state: Current graph state with canonical_role, location, country

    Returns:
        Dict with search_plan, title_variants, date_range_days
    """
    canonical_role = state.get("canonical_role", "")
    location = state.get("location", "")
    country = state.get("country", "us")
    seniority = state.get("seniority", "")

    if not config.is_valid():
        # Fallback plan without LLM
        return {
            "search_plan": {
                "canonical_title": canonical_role,
                "title_variants": [canonical_role],
                "location": location,
                "country_code": country,
                "date_range_days": 30,
                "target_count": 100,
            },
            "title_variants": [canonical_role],
            "date_range_days": 30,
            "target_posting_count": 100,
            "assumptions": ["Using fallback plan without LLM"],
            "warnings": state.get("warnings", []) + ["GOOGLE_API_KEY not configured"],
        }

    llm = ChatGoogleGenerativeAI(
        model=config.GEMINI_MODEL,
        google_api_key=config.GOOGLE_API_KEY,
        temperature=0.3,  # Slightly higher for creative variants
    )

    structured_llm = llm.with_structured_output(SearchPlan)

    prompt = f"""Create a job search plan for market research.

Role: {canonical_role}
Seniority: {seniority or "Not specified"}
Location: {location}
Country: {country}

Generate 2-4 alternative job title variants that employers might use.
Consider:
- Common synonyms (e.g., "Software Engineer" vs "Software Developer")
- Regional variations (e.g., "Data Analyst" vs "Data Scientist")
- Seniority prefixes if specified (e.g., "Senior", "Junior", "Lead")

Set appropriate parameters:
- date_range_days: Start with 30 days
- target_count: Aim for 100 postings
- country_code: Two-letter code (e.g., 'us', 'gb', 'in', 'de')

If any details are ambiguous, make reasonable assumptions and record them.
"""

    plan: SearchPlan = structured_llm.invoke(prompt)

    # Extract values from plan
    plan_dict = plan.model_dump()

    return {
        "search_plan": plan_dict,
        "title_variants": plan.title_variants,
        "date_range_days": plan.date_range_days,
        "target_posting_count": plan.target_count,
        "canonical_role": plan.canonical_title,  # Update with normalized version
        "country": plan.country_code.lower(),
        "currency": plan.currency,
        "employment_type": plan.employment_type,
        "seniority": plan.seniority or seniority,
        "assumptions": state.get("assumptions", []) + plan.assumptions,
    }
