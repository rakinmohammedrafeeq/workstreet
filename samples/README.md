# Sample Runs

This directory contains example workstreet analyses demonstrating different request patterns and agent behaviors.

## Overview

Each sample includes:
- **request.json**: Original user request with metadata
- **brief.json**: Complete `MarketBrief` Pydantic model (JSON)
- **brief.md**: Human-readable market intelligence report
- **run_metadata.json**: Execution details (thread ID, search attempts, clarification flow)
- **README.md**: Explanation of the sample scenario

## Available Samples

### 1. Clear Request (No Clarification)

**Directory**: `clear_request/`

**Request**: "Data Analyst, Bangalore"

**Behavior**:
- Request is unambiguous (clear job title + specific location)
- Agent proceeds directly to search planning
- No human-in-the-loop interrupt
- Single search execution
- Complete market analysis and report generation

**Purpose**: Demonstrates the happy path where the agent has all necessary information upfront.

---

### 2. Ambiguous Request (With Clarification)

**Directory**: `ambiguous_request/`

**Request**: "Engineer, Texas"

**Behavior**:
- Request is ambiguous (vague title "Engineer", large region "Texas")
- Agent triggers human-in-the-loop interrupt using `interrupt()`
- Asks targeted questions:
  - Which engineering discipline? (Software, Mechanical, Civil, etc.)
  - Which city or region in Texas? (Austin, Houston, Dallas, San Antonio, etc.)
  - What seniority level? (Entry, Mid, Senior)
- After receiving answers, agent resumes with `Command(resume=...)`
- Proceeds to search with clarified parameters

**Purpose**: Demonstrates LangGraph's interrupt/resume mechanism for ambiguous requests.

---

## Generating Real Samples

The samples in this directory are placeholder templates. To generate real market intelligence briefs:

### Prerequisites

1. Add API keys to `.env`:
   ```bash
   GOOGLE_API_KEY=your_key_here
   ADZUNA_APP_ID=your_id_here
   ADZUNA_APP_KEY=your_key_here
   ```

2. Ensure dependencies are installed:
   ```bash
   pip install -r requirements.txt
   ```

### Generation Script

Run the sample generation script:

```bash
python scripts/generate_samples.py
```

This will:
- Execute the graph for both sample requests
- Save complete outputs (JSON + Markdown)
- Capture thread IDs and run metadata
- Preserve evidence references (posting IDs)
- Include search attempt counts and timings

### Manual Generation

You can also generate samples through the Streamlit UI:

```bash
streamlit run app.py
```

Then:
1. Submit each sample request
2. Answer any clarification questions
3. Wait for the analysis to complete
4. Download the JSON and Markdown reports
5. Copy them to the appropriate `samples/` subdirectory
6. Manually create `run_metadata.json` with thread ID and execution details

---

## Sample Structure

Each sample directory follows this structure:

```
samples/
├── clear_request/
│   ├── README.md              # Scenario explanation
│   ├── request.json           # Input request
│   ├── brief.json             # Complete MarketBrief (Pydantic)
│   ├── brief.md               # Markdown report
│   └── run_metadata.json      # Execution metadata
│
└── ambiguous_request/
    ├── README.md
    ├── request.json
    ├── clarifications.json    # Q&A from interrupt
    ├── brief.json
    ├── brief.md
    └── run_metadata.json
```

---

## Understanding the Samples

### request.json

Captures the original user input and preferences:

```json
{
  "request": "Data Analyst, Bangalore",
  "currency": "INR",
  "submitted_at": "2024-12-12T10:30:00Z"
}
```

### clarifications.json (ambiguous requests only)

Records the human-in-the-loop interaction:

```json
{
  "questions": [
    "Which engineering discipline are you hiring for?",
    "Which city or region in Texas?",
    "What seniority level are you targeting?"
  ],
  "answers": {
    "discipline": "Software Engineering",
    "location": "Austin",
    "seniority": "Mid-level"
  }
}
```

### run_metadata.json

Execution details:

```json
{
  "thread_id": "sample-clear-20241212",
  "clarification_needed": false,
  "search_attempts": 1,
  "total_postings_fetched": 142,
  "duplicates_removed": 18,
  "relevant_postings": 124,
  "analyzed_postings": 124,
  "execution_time_seconds": 45.3,
  "api_errors": []
}
```

### brief.json

Complete Pydantic `MarketBrief` model serialized to JSON. Includes:
- Summary
- Demand, compensation, and skills insights
- Recommendations
- Hiring outlook
- Top employers and skills
- Complete run metadata with evidence references

### brief.md

Human-readable Markdown report formatted for:
- Customer success manager stakeholders
- Hiring managers
- Executive summaries
- Documentation and knowledge base

---

## Notes

- **API Credits**: Running real samples consumes API credits from Adzuna and Google AI.
- **Timing**: Each sample takes 30-60 seconds to generate.
- **Data Freshness**: Job market data is live and changes constantly. Generated samples reflect the state of the market at generation time.
- **Privacy**: Do not commit confidential hiring requests or internal salary targets to this public repository.

---

**workstreet** - Evidence-backed talent market intelligence.
