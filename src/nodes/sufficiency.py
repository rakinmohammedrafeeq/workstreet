"""Sufficiency checking and search broadening nodes."""

from ..state import GraphState


def check_sufficiency(state: GraphState) -> dict:
    """Check if we have enough postings or should broaden search.

    This is a decision node used in conditional routing.
    Returns the state unchanged - routing logic uses state values.

    Args:
        state: Current graph state

    Returns:
        Empty dict (no state updates)
    """
    # This node doesn't update state, just used for routing
    # The conditional edge checks:
    # - len(state["unique_postings"]) >= MIN_POSTINGS_THRESHOLD
    # - state["search_attempt"] >= MAX_SEARCH_RETRIES
    return {}


def broaden_search(state: GraphState) -> dict:
    """Broaden search parameters for next attempt.

    Increments search_attempt and expands date_range_days:
    - Attempt 0: 30 days
    - Attempt 1: 60 days
    - Attempt 2: 90 days

    Args:
        state: Current graph state

    Returns:
        Dict with updated search_attempt and date_range_days
    """
    current_attempt = state.get("search_attempt", 0)
    current_range = state.get("date_range_days", 30)

    new_attempt = current_attempt + 1

    # Expand date range: 30 -> 60 -> 90
    if current_range == 30:
        new_range = 60
    elif current_range == 60:
        new_range = 90
    else:
        new_range = current_range + 30  # Continue expanding by 30 days

    warnings = state.get("warnings", [])
    warnings.append(
        f"Insufficient postings ({len(state.get('unique_postings', []))}), "
        f"broadening search to {new_range} days (attempt {new_attempt + 1})"
    )

    return {
        "search_attempt": new_attempt,
        "date_range_days": new_range,
        "warnings": warnings,
    }
