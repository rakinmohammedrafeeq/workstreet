"""Clarification node: ask user questions and parse their answers."""

from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.types import interrupt

from ..config import config
from ..state import GraphState


def clarify_request(state: GraphState) -> dict:
    """Request clarification from user and parse their responses.

    Uses LangGraph's interrupt() to pause execution and collect user input.
    After resume, parses the answers to extract canonical role, location, country.

    Args:
        state: Current graph state with clarification_questions

    Returns:
        Dict with updates including canonical_role, location, country
    """
    questions = state.get("clarification_questions", [])

    # Check if we already have answers (after resume)
    answers = state.get("clarification_answers", {})

    if not answers:
        # First pass: interrupt to collect answers
        interrupt_value = {
            "questions": questions,
            "message": "Please provide answers to continue the market research.",
        }
        reply = interrupt(interrupt_value)
        answers = reply.get("answers", reply) if isinstance(reply, dict) else {}
        if not answers or not all(str(answers.get(q, "")).strip() for q in questions):
            raise ValueError("Please answer all clarification questions.")

    # Second pass: parse the answers
    if not config.is_valid():
        return {
            "canonical_role": "unknown",
            "location": "unknown",
            "country": "us",
            "warnings": state.get("warnings", []) + ["Cannot parse answers without GOOGLE_API_KEY"],
        }

    llm = ChatGoogleGenerativeAI(
        model=config.GEMINI_MODEL, google_api_key=config.GOOGLE_API_KEY, temperature=0.1
    )

    # Combine questions and answers for context
    qa_text = "\n".join([f"Q: {q}\nA: {answers.get(q, 'Not answered')}" for q in questions])

    prompt = f"""Parse the following Q&A to extract hiring request details:

Original request: {state.get("original_request", "")}
{qa_text}

Extract:
- canonical_role: The job title/role (normalize to standard form)
- location: City or region
- country: Two-letter country code (e.g., 'us', 'gb', 'in', 'de')
- seniority: Seniority level if mentioned (e.g., 'senior', 'junior', 'mid')

Format as: role|location|country|seniority
If any field is not clear, use 'unknown' for role/location, 'us' for country, and empty for seniority.
"""

    result = llm.invoke(prompt)
    parts = result.content.strip().split("|")

    canonical_role = parts[0] if len(parts) > 0 else "unknown"
    location = parts[1] if len(parts) > 1 else "unknown"
    country = parts[2] if len(parts) > 2 else "us"
    seniority = parts[3] if len(parts) > 3 else ""

    return {
        "clarification_answers": answers,
        "canonical_role": canonical_role,
        "location": location,
        "country": country.lower(),
        "seniority": seniority,
        "employment_type": "full_time",  # Default
        "currency": state.get("currency", "USD"),
        "is_ambiguous": False,  # Clear now
    }
