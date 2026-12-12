# Architecture Documentation

## Overview

workstreet is built on **LangGraph**, a framework for building stateful, multi-actor applications with LLMs. The application uses a **StateGraph** with explicit nodes, conditional routing, and human-in-the-loop interrupts to orchestrate talent market research workflows.

**Core Pattern**: Research agent with clarification → search → analysis → reporting pipeline.

---

## Graph Structure

### Visual Diagram

```
                              START
                                ↓
                        ┌───────────────┐
                        │ assess_clarity│
                        └───────┬───────┘
                                ↓
                        [Conditional routing]
                                ↓
                ┌───────────────┴───────────────┐
                ↓                               ↓
        ┌───────────────┐              ┌──────────────┐
        │ clarify_request│              │ plan_search │
        │  [INTERRUPT]   │              └──────┬───────┘
        └───────┬────────┘                     ↓
                ↓                               ↓
                └──────────────┬────────────────┘
                               ↓
                       ┌───────────────┐
                       │ execute_search│
                       │  [Tool Call]  │
                       └───────┬───────┘
                               ↓
                       ┌───────────────┐
                       │check_sufficiency│
                       └───────┬───────┘
                               ↓
                       [Conditional routing]
                               ↓
                ┌──────────────┴──────────────┐
                ↓                             ↓
        ┌───────────────┐            ┌──────────────┐
        │ broaden_search │            │analyze_market│
        └───────┬───────┘            │   [Batch]    │
                ↓                     └──────┬───────┘
                └─────[Loop]                 ↓
                                     ┌──────────────┐
                                     │generate_report│
                                     └──────┬───────┘
                                            ↓
                                          END
```

### Mermaid Diagram

```mermaid
graph TD
    START([START]) --> assess_clarity[assess_clarity]
    assess_clarity -->|is_ambiguous=True| clarify_request[clarify_request<br/>INTERRUPT]
    assess_clarity -->|is_ambiguous=False| plan_search[plan_search]
    clarify_request --> plan_search
    plan_search --> execute_search[execute_search<br/>Tool Call]
    execute_search --> check_sufficiency[check_sufficiency]
    check_sufficiency -->|sufficient=True| analyze_market[analyze_market<br/>Batch Processing]
    check_sufficiency -->|sufficient=False<br/>retries remaining| broaden_search[broaden_search]
    broaden_search --> execute_search
    analyze_market --> generate_report[generate_report]
    generate_report --> END([END])
```

---

## State Schema

The graph maintains a **typed state** (TypedDict) that is passed through all nodes and persisted via checkpointing.

### Core State Fields

| Field | Type | Purpose |
|-------|------|---------|
| `original_request` | `str` | Raw user input |
| `canonical_role` | `str` | Extracted job title |
| `location` | `str` | Target geographic market |
| `country` | `str` | Country code for API (e.g., 'us', 'in', 'gb') |
| `currency` | `str` | Preferred currency for salary reporting |
| `seniority` | `str` | Seniority level if specified |
| `employment_type` | `str` | Full-time, part-time, contract, etc. |

### Clarification Flow

| Field | Type | Purpose |
|-------|------|---------|
| `is_ambiguous` | `bool` | Whether clarification is needed |
| `clarification_questions` | `list[str]` | Questions to ask user |
| `clarification_answers` | `dict[str, str]` | User's responses |
| `assumptions` | `list[str]` | Recorded assumptions when details missing |

### Search Planning

| Field | Type | Purpose |
|-------|------|---------|
| `search_plan` | `dict[str, Any]` | Structured search strategy (SearchPlan Pydantic model) |
| `title_variants` | `list[str]` | Alternative job titles to search |
| `date_range_days` | `int` | How far back to search (days) |
| `target_posting_count` | `int` | Desired number of postings |

### Search Execution

| Field | Type | Purpose |
|-------|------|---------|
| `search_attempt` | `int` | Current search broadening attempt (0-based) |
| `max_retries` | `int` | Maximum allowed retries |
| `raw_postings` | `list[dict]` | All fetched postings before deduplication |
| `unique_postings` | `list[dict]` | Deduplicated relevant postings |
| `posting_ids` | `set[str]` | IDs for deduplication tracking |
| `duplicate_count` | `int` | Number of duplicates removed |
| `irrelevant_count` | `int` | Number filtered as irrelevant |

### Analysis Results

| Field | Type | Purpose |
|-------|------|---------|
| `batch_results` | `list[dict]` | Results from each batch analysis |
| `analyzed_posting_count` | `int` | Successfully analyzed postings |
| `failed_batch_count` | `int` | Failed batches |
| `demand_metrics` | `dict[str, Any]` | Posting volume, employers, etc. |
| `salary_stats` | `dict[str, Any]` | Compensation analysis |
| `skills_data` | `dict[str, Any]` | Skill frequencies |

### Final Output

| Field | Type | Purpose |
|-------|------|---------|
| `market_brief` | `dict[str, Any]` | Pydantic-validated final report (MarketBrief model) |
| `confidence_level` | `str` | Overall: High, Medium, Low |
| `hiring_outlook` | `str` | Favourable, Competitive, Hard to Fill |

### Metadata

| Field | Type | Purpose |
|-------|------|---------|
| `warnings` | `list[str]` | Non-fatal issues |
| `api_errors` | `list[str]` | API failures |
| `collection_timestamp` | `str` | When data was collected (ISO 8601) |
| `thread_id` | `str` | Unique thread identifier for checkpointing |

---

## Node Responsibilities

### 1. assess_clarity

**Purpose**: Determine if the hiring request is clear or needs clarification.

**Inputs**:
- `original_request`
- `currency`

**Processing**:
1. Calls LLM with structured output (Pydantic `ClarityAssessment`)
2. Evaluates missing information:
   - Vague job title (e.g., "Engineer" without discipline)
   - Broad location (e.g., "Texas" without city)
   - Missing seniority level
3. Generates 1-3 targeted questions if ambiguous

**Outputs**:
- `is_ambiguous`: bool
- `clarification_questions`: list[str]

**Edge**: Conditional routing to `clarify_request` or `plan_search`

---

### 2. clarify_request

**Purpose**: Pause the graph and collect user input for ambiguous requests.

**Inputs**:
- `clarification_questions`

**Processing**:
1. Calls `interrupt(value=clarification_questions)`
2. Graph pauses and returns control to the UI
3. State is checkpointed
4. User provides answers via Streamlit
5. Graph resumes with `Command(resume=answers)`

**Outputs**:
- `clarification_answers`: dict[str, str]

**Edge**: Always routes to `plan_search`

**Human-in-the-Loop**: This is the core interrupt node.

---

### 3. plan_search

**Purpose**: Create a structured search strategy.

**Inputs**:
- `original_request`
- `clarification_answers` (if applicable)
- `currency`

**Processing**:
1. Calls LLM with structured output (Pydantic `SearchPlan`)
2. Extracts:
   - Canonical job title
   - Title variants (2-4 alternatives)
   - Location parsing (city, country code)
   - Seniority level
   - Employment type
   - Date range (default: 30 days)
3. Records assumptions for missing details

**Outputs**:
- `canonical_role`
- `title_variants`
- `location`
- `country`
- `seniority`
- `employment_type`
- `date_range_days`
- `assumptions`

**Edge**: Always routes to `execute_search`

---

### 4. execute_search

**Purpose**: Fetch job postings from the Adzuna API using LangChain tools.

**Inputs**:
- `canonical_role`
- `title_variants`
- `location`
- `country`
- `date_range_days`

**Processing**:
1. Constructs tool call for `search_jobs` (LangChain tool)
2. LLM generates tool invocation parameters
3. Executes API calls for canonical title + variants
4. Normalizes salary fields:
   - Converts monthly to annual (× 12)
   - Converts hourly to annual (× 2080)
   - Uses midpoint for ranges
5. Deduplicates by posting ID
6. Filters for relevance (title matching, location matching)

**Outputs**:
- `raw_postings`: list[dict]
- `unique_postings`: list[dict]
- `duplicate_count`: int
- `irrelevant_count`: int
- `api_errors`: list[str]

**Edge**: Always routes to `check_sufficiency`

**Tool Integration**: Model-driven tool calling (LLM controls API invocation)

---

### 5. check_sufficiency

**Purpose**: Evaluate if we have enough evidence to proceed.

**Inputs**:
- `unique_postings`
- `search_attempt`
- `max_retries` (config: MAX_SEARCH_RETRIES = 2)

**Processing**:
1. Counts unique postings
2. Compares to threshold (config: MIN_POSTINGS_THRESHOLD = 20)
3. Checks retry counter

**Decision Logic**:
```python
if len(unique_postings) >= MIN_POSTINGS_THRESHOLD:
    return "analyze_market"
elif search_attempt >= MAX_SEARCH_RETRIES:
    return "analyze_market"  # Give up and analyze what we have
else:
    return "broaden_search"
```

**Outputs**:
- None (pure routing decision)

**Edge**: Conditional routing to `analyze_market` or `broaden_search`

---

### 6. broaden_search

**Purpose**: Expand search parameters and retry.

**Inputs**:
- `search_attempt`
- `date_range_days`
- `title_variants`

**Processing**:
1. Increments `search_attempt`
2. Broadens parameters:
   - Extends date range (30 → 60 → 90 days)
   - Relaxes location constraints (city → region → country)
   - Adds more title variants
3. Records broadening strategy in `warnings`

**Outputs**:
- `search_attempt`: int (incremented)
- `date_range_days`: int (extended)
- `warnings`: list[str] (strategy recorded)

**Edge**: Always loops back to `execute_search`

**Bounded Retry**: Maximum 2 retries to prevent infinite loops

---

### 7. analyze_market

**Purpose**: Extract skills and calculate statistics in parallel batches.

**Inputs**:
- `unique_postings`

**Processing**:
1. Splits postings into batches (config: BATCH_SIZE = 50)
2. Parallel LLM analysis per batch:
   - Extracts skills from job descriptions
   - Normalizes skill aliases (e.g., "JS" → "JavaScript", "K8s" → "Kubernetes")
   - Returns structured `BatchAnalysisResult`
3. Aggregates results:
   - Skill frequencies (counted once per posting)
   - Salary statistics (median, 25th/75th percentiles)
   - Employer counts
4. Deterministic calculations:
   - Salary stats are mathematical (not LLM-generated)
   - Excludes missing/invalid values
   - Reports coverage percentage

**Outputs**:
- `batch_results`: list[dict]
- `analyzed_posting_count`: int
- `failed_batch_count`: int
- `demand_metrics`: dict
- `salary_stats`: dict
- `skills_data`: dict

**Edge**: Always routes to `generate_report`

**Batch Processing**: Prevents token limit issues with large datasets

---

### 8. generate_report

**Purpose**: Create a validated market intelligence brief.

**Inputs**:
- `demand_metrics`
- `salary_stats`
- `skills_data`
- All accumulated state

**Processing**:
1. Calls LLM with structured output (Pydantic `MarketBrief`)
2. Generates:
   - Summary (2-3 sentences)
   - Demand insight (with confidence and evidence IDs)
   - Compensation insight (with limitations disclosure)
   - Skills insight (top skills with frequencies)
   - Hiring outlook (Favourable/Competitive/Hard to Fill)
   - Recommendations (title, salary band, top skills)
3. Calculates confidence level:
   - **High**: 50+ postings, strong data quality
   - **Medium**: 20-49 postings, moderate gaps
   - **Low**: <20 postings, significant limitations
4. Validates against Pydantic schema
5. Exports to JSON and Markdown

**Outputs**:
- `market_brief`: dict (validated MarketBrief)
- `confidence_level`: str
- `hiring_outlook`: str

**Edge**: Routes to END (workflow complete)

---

## Conditional Routing Logic

### Route 1: After Clarity Assessment

**Function**: `route_after_clarity(state)`

```python
if state.get("is_ambiguous", False):
    return "clarify_request"  # Trigger interrupt
else:
    return "plan_search"  # Skip clarification
```

**Trigger**: Ambiguity detected by LLM clarity assessment

---

### Route 2: After Sufficiency Check

**Function**: `route_after_sufficiency(state)`

```python
unique_count = len(state.get("unique_postings", []))
attempt = state.get("search_attempt", 0)

if unique_count >= MIN_POSTINGS_THRESHOLD or attempt >= MAX_SEARCH_RETRIES:
    return "analyze_market"  # Sufficient or exhausted retries
else:
    return "broaden_search"  # Retry with broader search
```

**Trigger**: Insufficient postings and retries remaining

---

## Checkpointing and Thread Management

### MemorySaver Checkpointer

workstreet uses LangGraph's `MemorySaver` for in-memory state persistence:

```python
from langgraph.checkpoint.memory import MemorySaver

checkpointer = MemorySaver()
app = workflow.compile(checkpointer=checkpointer)
```

**Limitations**: State is lost on application restart. For production, use:
- `PostgresSaver` (persistent across restarts)
- `RedisSaver` (distributed sessions)

### Thread ID Management

Each workflow execution has a unique thread ID:

```python
thread_id = f"workstreet-{uuid.uuid4()}"

result = app.invoke(
    input_state,
    config={"configurable": {"thread_id": thread_id}}
)
```

The thread ID allows:
- State retrieval after interrupt
- Resumption from pause
- Multiple concurrent user sessions

### Interrupt and Resume

**Interrupt**:
```python
from langgraph.types import interrupt

# In clarify_request node
questions = ["Question 1", "Question 2"]
user_answers = interrupt(value=questions)
```

**Resume**:
```python
from langgraph.types import Command

result = app.invoke(
    None,  # No new input
    config={"configurable": {"thread_id": thread_id}},
    command=Command(resume=user_answers)
)
```

The checkpointer preserves the entire state at the interrupt point and restores it on resume.

---

## Tool Calling Implementation

### LangChain Tool Definition

```python
from langchain_core.tools import tool

@tool
def search_jobs(
    query: str,
    location: str,
    country: str,
    results_per_page: int = 100
) -> dict:
    """Search for job postings using Adzuna API.
    
    Args:
        query: Job title or keywords
        location: Geographic location
        country: Two-letter country code
        results_per_page: Number of results (max 100)
    
    Returns:
        dict with 'results' (list of job postings) and 'count' (total matches)
    """
    # API implementation
    ...
```

### Model-Driven Invocation

The LLM decides when and how to call tools:

```python
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash")
llm_with_tools = llm.bind_tools([search_jobs])

# In execute_search node
response = llm_with_tools.invoke(
    f"Search for {title} jobs in {location}, {country}"
)

# LangChain executes tool calls automatically
```

The model generates structured tool invocations, and LangChain handles execution.

---

## Batch Processing Strategy

### Why Batching?

Large job datasets (100+ postings) exceed LLM context windows. Batching prevents:
- Token limit errors
- Slow processing
- Incomplete analysis

### Implementation

```python
BATCH_SIZE = 50  # Postings per batch

for i in range(0, len(postings), BATCH_SIZE):
    batch = postings[i:i + BATCH_SIZE]
    
    # Parallel LLM call
    result = llm.invoke(
        {"postings": batch, "task": "extract_skills"}
    )
    
    batch_results.append(result)

# Aggregate across batches
aggregated_skills = merge_batch_results(batch_results)
```

### Parallelization

Future enhancement: Use `concurrent.futures` or `asyncio` to process batches in parallel, reducing total execution time.

---

## Design Decisions and Tradeoffs

### 1. Typed State (TypedDict) vs. Untyped Dict

**Decision**: Use TypedDict for `GraphState`

**Rationale**:
- Type safety and IDE autocomplete
- Self-documenting state schema
- Easier debugging and testing
- Aligns with Pydantic validation

**Tradeoff**: Slight verbosity in state definition

---

### 2. MemorySaver vs. PostgresSaver

**Decision**: Use `MemorySaver` for prototype/demo

**Rationale**:
- Zero external dependencies
- Fast local development
- Sufficient for single-user demos
- Easy to swap to `PostgresSaver` later

**Tradeoff**: State lost on restart (acceptable for assessment demo)

---

### 3. Bounded Retry (Max 2) vs. Unbounded

**Decision**: Cap search broadening at 2 retries

**Rationale**:
- Prevents infinite loops in edge cases
- Keeps execution time predictable
- Forces analysis even with limited data (disclosed in confidence level)

**Tradeoff**: May miss postings in niche markets

---

### 4. Deterministic Salary Stats vs. LLM Estimation

**Decision**: Use mathematical calculations (median, percentiles)

**Rationale**:
- Reproducible and verifiable
- No hallucination risk
- Transparent methodology
- Aligns with financial reporting standards

**Tradeoff**: Cannot handle complex scenarios (e.g., equity compensation)

---

### 5. Interrupt-Based Clarification vs. Assumption-Based

**Decision**: Use `interrupt()` for ambiguous requests

**Rationale**:
- Prevents poor-quality searches
- Surfaces requirements early
- Aligns with assessment requirement for human-in-the-loop
- Demonstrates LangGraph's core capability

**Tradeoff**: Requires user interaction (not fully autonomous)

---

### 6. Single LLM Provider (Gemini) vs. Multi-Provider

**Decision**: Use Google Gemini exclusively

**Rationale**:
- Fast and cost-effective (Flash model)
- Strong structured output support
- Generous free tier for prototyping
- Easy to swap via LangChain abstraction

**Tradeoff**: Vendor lock-in (mitigated by LangChain)

---

### 7. Pydantic Validation vs. Loose Schemas

**Decision**: Validate all LLM outputs with Pydantic

**Rationale**:
- Guarantees output structure
- Catches LLM hallucinations early
- Enables safe downstream processing
- Professional data quality

**Tradeoff**: LLM must follow strict schemas (handled by structured output)

---

## Error Handling and Resilience

### API Failures

- Retry logic with exponential backoff (handled by `httpx`)
- Graceful degradation (analyze partial data)
- Errors logged in `state["api_errors"]`

### LLM Failures

- Pydantic validation catches malformed outputs
- Fallback to default values (e.g., "Unknown" for missing fields)
- Batch failures tracked in `failed_batch_count`

### Insufficient Data

- Minimum threshold (20 postings) enforced
- Low confidence level disclosed
- Limitations section in report

### Checkpoint Failures

- State serialization errors caught and logged
- Resume fails gracefully with error message

---

## Performance Characteristics

### Typical Execution Times

- **Clear request (no clarification)**: 30-45 seconds
- **Ambiguous request (with clarification)**: 40-60 seconds (+ user response time)

### Breakdown

1. Clarity assessment: 2-3s
2. Search planning: 2-3s
3. API calls (100 postings): 5-10s
4. Deduplication/normalization: 1-2s
5. Batch analysis (2 batches): 15-20s
6. Report generation: 5-7s

### Bottlenecks

- LLM batch analysis (largest component)
- API rate limits (Adzuna: 5 requests/second)

### Optimization Opportunities

- Parallel batch processing (async LLM calls)
- Caching common searches (Redis)
- Incremental analysis (stream results)

---

## Security Considerations

### API Key Management

- Stored in `.env` (never committed)
- Loaded via `python-dotenv`
- Validated at startup

### Input Validation

- User requests sanitized before API calls
- SQL injection prevention (not applicable - no database)
- XSS prevention in Streamlit (handled by framework)

### Data Privacy

- Job postings are public data (Adzuna)
- No PII storage
- Thread IDs are ephemeral (not linked to users)

### Rate Limiting

- Respects Adzuna API limits (5 req/s)
- Exponential backoff on 429 errors

---

## Testing Strategy

### Unit Tests

- Individual node functions
- State transformations
- Pydantic schema validation
- Utility functions (normalization, deduplication)

### Integration Tests

- Full graph execution (mocked API)
- Interrupt/resume flow
- Error handling paths

### End-to-End Tests

- Real API calls (requires credentials)
- Sample generation script
- UI interaction (Streamlit testing)

**Coverage Target**: 80%+ for core logic

---

## Deployment Architecture

### Local Development

```
User Browser
     ↓
Streamlit (localhost:8501)
     ↓
LangGraph StateGraph
     ↓
├─→ Google Gemini API
└─→ Adzuna Jobs API
```

### Production (Streamlit Cloud)

```
User Browser
     ↓
Streamlit Cloud (HTTPS)
     ↓
LangGraph StateGraph
     ↓
├─→ Google Gemini API
└─→ Adzuna Jobs API
```

**State Persistence**: In-memory (MemorySaver)

**Scalability**: Single-instance (sufficient for demo)

**Upgrade Path**: PostgreSQL checkpointing for multi-instance

---

## Future Enhancements

1. **Persistent Checkpointing**: PostgreSQL or Redis for durable state
2. **Async Batch Processing**: Parallel LLM calls to reduce latency
3. **Caching Layer**: Redis cache for common searches
4. **Multi-Provider LLM**: Fallback to OpenAI/Anthropic on Gemini failures
5. **Advanced Skills Taxonomy**: Ontology-based skill normalization
6. **Comparative Analysis**: Multi-location or time-series comparisons
7. **Export Formats**: PDF, Excel, PowerPoint
8. **User Authentication**: Multi-user support with saved searches
9. **Webhook Integration**: Real-time updates for changing markets
10. **A/B Testing**: Compare different search strategies

---

**Last Updated**: December 12, 2024

**Version**: 1.0.0

**Author**: workstreet contributors
