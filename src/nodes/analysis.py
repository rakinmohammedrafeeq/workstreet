"""Analysis node: batch LLM analysis of job postings."""

from ..state import GraphState


def analyze_market(state: GraphState) -> dict:
    """Perform batched LLM analysis of collected job postings.

    Currently a placeholder. Will implement batched skill extraction
    and market insights after services are ready.

    Args:
        state: Current graph state with unique_postings

    Returns:
        Dict with analysis results
    """
    # TODO: Batched analysis will be implemented after analysis services are ready
    # This will:
    # 1. Split unique_postings into batches (config.BATCH_SIZE)
    # 2. For each batch, extract skills using LLM
    # 3. Aggregate demand metrics, salary stats, skill frequencies
    # 4. Store results in batch_results

    unique_postings = state.get("unique_postings", [])

    return {
        "analyzed_posting_count": len(unique_postings),
        "batch_results": [],
        "failed_batch_count": 0,
        "demand_metrics": {},
        "salary_stats": {},
        "skills_data": {},
    }
