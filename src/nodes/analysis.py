"""Analysis node: batch LLM analysis of job postings."""

from ..config import config
from ..schemas import NormalizedPosting
from ..services import aggregate_skills, analyze_salaries, extract_skills_batch
from ..state import GraphState


def analyze_market(state: GraphState) -> dict:
    """Perform batched LLM analysis of collected job postings.

    Extracts skills using LLM in batches, computes salary statistics,
    and aggregates demand metrics.

    Args:
        state: Current graph state with unique_postings

    Returns:
        Dict with analysis results
    """
    unique_postings_data = state.get("unique_postings", [])

    if not unique_postings_data:
        return {
            "analyzed_posting_count": 0,
            "batch_results": [],
            "failed_batch_count": 0,
            "demand_metrics": {},
            "salary_stats": {},
            "skills_data": {},
        }

    # Convert to NormalizedPosting objects
    postings = [NormalizedPosting(**p) for p in unique_postings_data]

    # Analyze salaries
    currency = state.get("currency", "USD")
    salary_stats = analyze_salaries(postings, currency)

    # Extract skills in batches
    batch_size = config.BATCH_SIZE
    batch_results = []
    failed_count = 0

    for i in range(0, len(postings), batch_size):
        batch = postings[i : i + batch_size]
        batch_id = i // batch_size

        try:
            result = extract_skills_batch(batch, batch_id)
            batch_results.append(result.model_dump())
        except Exception:
            # Failed batch, increment counter and continue
            failed_count += 1

    # Aggregate skills across batches
    if batch_results:
        # Convert back to BatchAnalysisResult objects for aggregation
        from ..schemas import BatchAnalysisResult

        batch_objs = [BatchAnalysisResult(**b) for b in batch_results]
        skill_frequencies = aggregate_skills(batch_objs)
        skills_data = {
            "top_skills": [sf.model_dump() for sf in skill_frequencies[:20]],
            "total_unique_skills": len(skill_frequencies),
        }
    else:
        skills_data = {"top_skills": [], "total_unique_skills": 0}

    # Compute demand metrics
    employer_counts = {}
    for posting in postings:
        employer = posting.employer
        employer_counts[employer] = employer_counts.get(employer, 0) + 1

    top_employers = sorted(employer_counts.items(), key=lambda x: x[1], reverse=True)[
        :10
    ]

    demand_metrics = {
        "total_postings": len(postings),
        "unique_employers": len(employer_counts),
        "top_employers": top_employers,
    }

    return {
        "analyzed_posting_count": len(postings),
        "batch_results": batch_results,
        "failed_batch_count": failed_count,
        "demand_metrics": demand_metrics,
        "salary_stats": salary_stats,
        "skills_data": skills_data,
    }
