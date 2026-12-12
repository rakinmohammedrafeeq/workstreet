# Ambiguous Request Sample: Engineer, Texas

## Scenario

This sample demonstrates **human-in-the-loop clarification** for an ambiguous hiring request.

**Request**: "Engineer, Texas"

**Currency**: USD (US Dollars)

## Agent Behavior

### 1. Clarity Assessment (assess_clarity node)

The agent evaluates the request and identifies ambiguities:
- ⚠️ Job title is vague: "Engineer" (which discipline?)
- ⚠️ Location is too broad: "Texas" (which city?)
- ⚠️ Missing seniority level

**Decision**: Trigger human-in-the-loop interrupt

### 2. Clarification Request (clarify_request node)

The agent generates targeted questions using an LLM:

```python
questions = [
    "Which engineering discipline are you hiring for? (e.g., Software, Mechanical, Civil, Electrical, Chemical)",
    "Which city or region in Texas? (e.g., Austin, Houston, Dallas, San Antonio, Fort Worth)",
    "What seniority level are you targeting? (e.g., Entry-level, Mid-level, Senior, Lead)"
]
```

**Graph Interrupt**: The workflow pauses using `interrupt(value=questions)`.

The state is checkpointed, preserving:
- Original request
- Clarity assessment
- Generated questions
- Thread ID

### 3. User Response (via Streamlit UI)

The user provides answers:

```json
{
  "discipline": "Software Engineering",
  "location": "Austin",
  "seniority": "Mid-level"
}
```

### 4. Graph Resumption

The workflow resumes using `Command(resume=clarification_answers)`:

```python
app.invoke(
    None,
    config={
        "configurable": {"thread_id": "sample-ambiguous-texas-eng"}
    },
    command=Command(resume=clarification_answers)
)
```

The clarification answers are merged into the state, and execution continues.

### 5. Search Planning (plan_search node)

Now with complete information, the agent generates a refined search plan:

```python
SearchPlan(
    canonical_title="Software Engineer",
    title_variants=[
        "Full Stack Developer",
        "Backend Developer",
        "Frontend Developer",
        "Software Developer"
    ],
    location="Austin, TX",
    country_code="us",
    date_range_days=30,
    target_count=100,
    currency="USD",
    seniority="Mid-level",
    employment_type="full_time",
    assumptions=[
        "Focusing on Austin metro area",
        "Assuming mid-level = 3-5 years experience"
    ]
)
```

### 6. Remaining Workflow

The workflow proceeds identically to the clear request sample:
- execute_search
- check_sufficiency
- analyze_market
- generate_report

---

## Graph Flow

```
START
  ↓
assess_clarity → [is_ambiguous = True]
  ↓
clarify_request → interrupt(questions)
  ↓
[PAUSE - Wait for user input]
  ↓
resume(answers)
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

**Human-in-the-loop**: Triggered at `clarify_request` node

---

## Key Observations

1. **Ambiguity Detection**: LLM identifies missing critical information
2. **Targeted Questions**: Agent generates 1-3 focused questions (not generic surveys)
3. **State Preservation**: Checkpointer maintains thread state during interrupt
4. **Seamless Resumption**: Graph continues from the exact point of interruption
5. **Recorded Assumptions**: Agent documents any remaining assumptions after clarification

---

## Files in This Sample

- `request.json`: Original user request
- `clarifications.json`: Questions asked + user answers
- `brief.json`: Complete MarketBrief (Pydantic model)
- `brief.md`: Human-readable report
- `run_metadata.json`: Thread ID, timing, posting counts

---

## Technical Implementation

### Interrupt Mechanism

```python
# In clarify_request node
from langgraph.types import interrupt

questions = generate_clarification_questions(state)
user_answers = interrupt(value=questions)
return {"clarification_answers": user_answers}
```

### Resumption from UI

```python
# In Streamlit app
if st.button("Submit Answers"):
    result = app.invoke(
        None,
        config={"configurable": {"thread_id": thread_id}},
        command=Command(resume=answers)
    )
```

### State Checkpointing

The `MemorySaver` checkpointer serializes the entire `GraphState` at the interrupt:
- Original request
- Clarity assessment
- Generated questions
- Thread ID
- All accumulated state fields

When resumed, the state is restored and the workflow continues from `clarify_request → plan_search`.

---

## Why This Matters

This sample demonstrates a **key assessment requirement**:

> "The agent should ask clarifying questions when the hiring request is ambiguous rather than making assumptions."

The human-in-the-loop pattern:
1. Prevents poor-quality searches from vague inputs
2. Surfaces missing requirements early
3. Enables customer success managers to refine requests interactively
4. Documents the clarification process for audit trails

---

**workstreet** - Evidence-backed talent market intelligence.
