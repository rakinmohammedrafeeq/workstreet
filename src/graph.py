"""LangGraph StateGraph definition for workstreet market research workflow."""

from typing import Literal

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph

from .config import config
from .nodes import (
    analyze_market,
    assess_clarity,
    broaden_search,
    check_sufficiency,
    clarify_request,
    execute_search,
    generate_report,
    plan_search,
)
from .state import GraphState


def route_after_clarity(state: GraphState) -> Literal["clarify_request", "plan_search"]:
    """Conditional routing after clarity assessment.

    If the request is ambiguous, route to clarification.
    Otherwise proceed directly to search planning.

    Args:
        state: Current graph state

    Returns:
        Next node name
    """
    if state.get("is_ambiguous", False):
        return "clarify_request"
    return "plan_search"


def route_after_sufficiency(
    state: GraphState,
) -> Literal["analyze_market", "broaden_search"]:
    """Conditional routing after sufficiency check.

    If we have enough postings OR reached max retries, proceed to analysis.
    Otherwise broaden the search and retry.

    Args:
        state: Current graph state

    Returns:
        Next node name
    """
    unique_count = len(state.get("unique_postings", []))
    attempt = state.get("search_attempt", 0)

    # Proceed to analysis if:
    # - We have enough postings, OR
    # - We've exhausted retry attempts
    if (
        unique_count >= config.MIN_POSTINGS_THRESHOLD
        or attempt >= config.MAX_SEARCH_RETRIES
    ):
        return "analyze_market"

    return "broaden_search"


def build_graph() -> StateGraph:
    """Build and compile the market research StateGraph.

    Graph structure:
    1. assess_clarity (entry) -> conditional routing
    2a. If ambiguous: clarify_request -> plan_search
    2b. If clear: plan_search
    3. plan_search -> execute_search
    4. execute_search -> check_sufficiency
    5. check_sufficiency -> conditional routing
    5a. If sufficient: analyze_market
    5b. If insufficient: broaden_search -> execute_search (loop)
    6. analyze_market -> generate_report
    7. generate_report (finish)

    Returns:
        Compiled StateGraph with MemorySaver checkpointer
    """
    # Create the graph
    workflow = StateGraph(GraphState)

    # Add all nodes
    workflow.add_node("assess_clarity", assess_clarity)
    workflow.add_node("clarify_request", clarify_request)
    workflow.add_node("plan_search", plan_search)
    workflow.add_node("execute_search", execute_search)
    workflow.add_node("check_sufficiency", check_sufficiency)
    workflow.add_node("broaden_search", broaden_search)
    workflow.add_node("analyze_market", analyze_market)
    workflow.add_node("generate_report", generate_report)

    # Set entry point
    workflow.set_entry_point("assess_clarity")

    # Add edges
    # Conditional: assess_clarity -> clarify_request OR plan_search
    workflow.add_conditional_edges(
        "assess_clarity",
        route_after_clarity,
        {
            "clarify_request": "clarify_request",
            "plan_search": "plan_search",
        },
    )

    # clarify_request -> plan_search
    workflow.add_edge("clarify_request", "plan_search")

    # plan_search -> execute_search
    workflow.add_edge("plan_search", "execute_search")

    # execute_search -> check_sufficiency
    workflow.add_edge("execute_search", "check_sufficiency")

    # Conditional: check_sufficiency -> analyze_market OR broaden_search
    workflow.add_conditional_edges(
        "check_sufficiency",
        route_after_sufficiency,
        {
            "analyze_market": "analyze_market",
            "broaden_search": "broaden_search",
        },
    )

    # broaden_search -> execute_search (loop back)
    workflow.add_edge("broaden_search", "execute_search")

    # analyze_market -> generate_report
    workflow.add_edge("analyze_market", "generate_report")

    # Set finish point
    workflow.add_edge("generate_report", END)

    # Compile with checkpointer for human-in-the-loop
    checkpointer = MemorySaver()
    app = workflow.compile(checkpointer=checkpointer)

    return app
