# Clear Request Sample: Data Analyst, Bangalore

## Scenario

This sample demonstrates the **happy path** where the user provides an unambiguous hiring request.

**Request**: "Data Analyst, Bangalore"

**Currency**: INR (Indian Rupees)

## Agent Behavior

### 1. Clarity Assessment (assess_clarity node)

The agent evaluates the request and determines:
- ✅ Job title is clear: "Data Analyst"
- ✅ Location is specific: "Bangalore" (Bengaluru, Karnataka, India)
- ✅ No ambiguity present

**Decision**: Route directly to `plan_search` (skip clarification interrupt)

### 2. Search Planning (plan_search node)

The agent generates a structured search plan:

```python
SearchPlan(
    canonical_title="Data Analyst",
    title_variants=[
        "Business Analyst",
        "Data Scientist",
        "Analytics Engineer",
        "BI Analyst"
    ],
    location="Bangalore",
    country_code="in",
    date_range_days=30,
    target_count=100,
    currency="INR",
    seniority=None,
    employment_type="full_time",
    assumptions=[]
)
```

### 3. Search Execution (execute_search node)

- Calls Adzuna Jobs API with canonical title + variants
- Fetches postings from last 30 days
- Normalizes salary fields (annual, monthly, hourly → annual)
- Deduplicates by posting ID
- Filters for relevance

### 4. Sufficiency Check (check_sufficiency node)

- Evaluates posting count: `unique_postings >= MIN_POSTINGS_THRESHOLD`
- **Result**: Sufficient evidence (single search attempt)

**Decision**: Route to `analyze_market`

### 5. Market Analysis (analyze_market node)

Processes postings in batches:
- Extracts skills using LLM (batch size: 50 postings)
- Normalizes skill aliases (e.g., "Python 3" → "Python")
- Aggregates frequencies
- Calculates salary statistics (median, 25th/75th percentiles)
- Identifies top employers

### 6. Report Generation (generate_report node)

Generates validated `MarketBrief` Pydantic model with:
- Market summary
- Demand, compensation, and skills insights
- Confidence levels (High/Medium/Low)
- Hiring outlook (Favourable/Competitive/Hard to Fill)
- Actionable recommendations
- Evidence references (posting IDs)

---

## Graph Flow

```
START
  ↓
assess_clarity → [is_ambiguous = False]
  ↓
plan_search
  ↓
execute_search
  ↓
check_sufficiency → [sufficient = True, attempt = 0]
  ↓
analyze_market
  ↓
generate_report
  ↓
END
```

**Human-in-the-loop**: Not triggered (request was clear)

---

## Key Observations

1. **No Clarification Needed**: The request provided all necessary information upfront
2. **Single Search Attempt**: First search yielded sufficient evidence
3. **High Confidence**: Large sample size (100+ postings) enables high-confidence insights
4. **Rich Evidence**: Bangalore's active tech market provides strong data

---

## Files in This Sample

- `request.json`: Original user request
- `brief.json`: Complete MarketBrief (Pydantic model)
- `brief.md`: Human-readable report
- `run_metadata.json`: Thread ID, timing, posting counts

---

## Technical Notes

**Thread Management**: This run uses a unique thread ID stored in `run_metadata.json`. The LangGraph checkpointer preserves state across all nodes.

**Currency Handling**: Salaries are reported in INR (₹) as specified in the request. The agent normalizes mixed salary periods (monthly, annual) to annual figures.

**Skill Extraction**: The LLM analyzes job descriptions and extracts technical skills, normalizing common aliases (e.g., "Machine Learning" and "ML" → "Machine Learning").

**Confidence Assessment**: Confidence is based on posting count and data quality:
- **High**: 50+ postings, strong salary disclosure
- **Medium**: 20-49 postings, moderate gaps
- **Low**: <20 postings, significant limitations

---

**workstreet** - Evidence-backed talent market intelligence.
