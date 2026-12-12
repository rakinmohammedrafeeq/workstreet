"""Intake node: assess whether the request is clear or needs clarification."""

from langchain_google_genai import ChatGoogleGenerativeAI

from ..config import config
from ..schemas import ClarityAssessment
from ..state import GraphState


def assess_clarity(state: GraphState) -> dict:
    """Assess whether the hiring request is clear or needs clarification.

    Determines if the request contains sufficient information:
    - Job role/title
    - Location (city/region)
    - Country

    If information is missing, sets is_ambiguous=True and generates
    clarification questions. Otherwise extracts canonical values.

    Args:
        state: Current graph state with original_request

    Returns:
        Dict with updates to state fields
    """
    original_request = state.get("original_request", "")

    # A bare engineering title has multiple disciplines and needs a scope.
    if original_request.lower().split(",")[0].strip() in {"engineer", "engineers"}:
        return {
            "is_ambiguous": True,
            "clarification_questions": [
                "Which engineering discipline are you hiring for?",
                "Which city and country should we search?",
                "What seniority level should we target?",
            ],
        }

    if not config.is_valid():
        return {
            "is_ambiguous": False,
            "canonical_role": "unknown",
            "location": "unknown",
            "country": "us",
            "clarification_questions": [],
            "warnings": state.get("warnings", []) + ["GOOGLE_API_KEY not configured"],
        }

    llm = ChatGoogleGenerativeAI(
        model=config.GEMINI_MODEL, google_api_key=config.GOOGLE_API_KEY, temperature=0.1
    )

    structured_llm = llm.with_structured_output(ClarityAssessment)

    prompt = f"""You are assessing a hiring request for clarity.

A clear request must contain:
1. A job role or title (e.g., "Software Engineer", "Data Analyst")
2. A location (e.g., "London", "San Francisco", "remote in Germany")
3. Enough context to determine the country

Request: "{original_request}"

Analyze this request. If critical information is missing, generate 1-3 targeted questions.
Keep questions concise and specific. Focus only on essential missing details.

Examples of GOOD questions:
- "Which city or region are you hiring in?"
- "What specific role or job title are you looking for?"
- "Which country is this position located in?"

Examples of BAD questions (too detailed, not essential):
- "What programming languages should the candidate know?"
- "What is the expected salary range?"
- "How many years of experience required?"
"""

    assessment: ClarityAssessment = structured_llm.invoke(prompt)

    if assessment.is_clear:
        # Extract canonical values using LLM
        extraction_prompt = f"""Extract the following from this hiring request:

Request: "{original_request}"

Provide:
- canonical_role: The job title/role (normalize to standard form)
- location: City or region
- country: Two-letter country code (e.g., 'us', 'gb', 'in', 'de')

Format as: role|location|country"""

        extraction_result = llm.invoke(extraction_prompt)
        parts = extraction_result.content.strip().split("|")

        canonical_role = parts[0] if len(parts) > 0 else "unknown"
        location = parts[1] if len(parts) > 1 else "unknown"
        country = parts[2] if len(parts) > 2 else "us"

        return {
            "is_ambiguous": False,
            "canonical_role": canonical_role,
            "location": location,
            "country": country.lower(),
            "clarification_questions": [],
            "employment_type": "full_time",  # Default
            "currency": state.get("currency", "USD"),
            "seniority": "",
        }
    else:
        return {
            "is_ambiguous": True,
            "clarification_questions": assessment.questions[:3]
            or ["Which role, city and country should we search?"],  # Max 3 questions
            "canonical_role": "",
            "location": "",
            "country": "",
        }
