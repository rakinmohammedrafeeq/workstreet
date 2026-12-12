# workstreet.

**Know the market. Hire smarter.**

Evidence-backed talent market intelligence powered by human-in-the-loop agentic workflows.

---

## Overview

workstreet is an AI-powered talent market intelligence agent built with LangGraph that helps customer success managers make data-driven hiring decisions. By analyzing real job postings from live APIs, workstreet provides actionable insights on market demand, compensation trends, and skill requirements—all backed by transparent evidence and confidence scoring.

## Features

- **🤖 Agentic Workflow**: Built on LangGraph StateGraph with explicit nodes, conditional routing, and typed state
- **🔄 Human-in-the-Loop**: Real graph interrupts for clarifying ambiguous requests using `interrupt()` and `Command(resume=...)`
- **🛠️ Model-Driven Tool Calling**: LLM-controlled job API integration with LangChain tools
- **🔍 Intelligent Search**: Automatic search broadening with bounded retries when evidence is insufficient
- **📊 Batch Analysis**: Parallel processing for large datasets (200+ postings)
- **💰 Compensation Intelligence**: Deterministic salary statistics with currency normalization
- **🎯 Skills Analysis**: LLM-powered skill extraction with alias normalization
- **📈 Confidence Scoring**: Evidence-based confidence labels (High/Medium/Low) for all insights
- **🎲 Hiring Outlook**: Directional market assessment (Favourable/Competitive/Hard to Fill)
- **📄 Structured Reports**: Validated Pydantic outputs with JSON and Markdown exports

## Architecture

```
START
  ↓
Assess Clarity
  ↓
[Conditional: Clear vs Ambiguous]
  ↓
  ├─→ Clear: Plan Search
  ↓
  └─→ Ambiguous: Clarification Interrupt (human-in-the-loop)
      ↓
      Resume → Plan Search
  ↓
Execute Search (model-driven tool calling)
  ↓
Normalize & Deduplicate
  ↓
Check Sufficiency
  ↓
[Conditional: Sufficient vs Insufficient]
  ↓
  ├─→ Sufficient: Analyze Market
  ↓
  └─→ Insufficient: Broaden Search (max 2 retries)
      ↓
      Loop back → Execute Search
  ↓
Batched LLM Analysis (parallel)
  ↓
Aggregate Results
  ↓
Calculate Statistics (deterministic)
  ↓
Generate Pydantic Report
  ↓
END
```

### Technology Stack

- **Backend**: Python 3.10+
- **Agent Framework**: LangGraph, LangChain
- **LLM**: Google Gemini (via langchain-google-genai)
- **Jobs API**: Adzuna
- **UI**: Streamlit
- **Data Validation**: Pydantic
- **Testing**: Pytest
- **Code Quality**: Ruff

## Installation

1. **Clone the repository**:
```bash
git clone https://github.com/rakinmohammedrafeeq/workstreet.git
cd workstreet
```

2. **Create a virtual environment**:
```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**:
```bash
cp .env.example .env
```

Edit `.env` and add your API keys:
- `GOOGLE_API_KEY`: Get from [Google AI Studio](https://makersuite.google.com/app/apikey)
- `ADZUNA_APP_ID` and `ADZUNA_APP_KEY`: Get from [Adzuna API](https://developer.adzuna.com/)

## Usage

**Start the application**:
```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`.

### Example Requests

**Clear request** (no clarification needed):
```
Data Analyst, Bangalore
```

**Ambiguous request** (triggers clarification):
```
Engineer, Texas
```

The agent will pause and ask targeted questions like:
- Which engineering discipline are you hiring for?
- Which city or region in Texas?
- What seniority level are you targeting?

### Sample Runs

See `samples/` directory for complete example analyses:
- `samples/clear_request/` - Data Analyst, Bangalore (no clarification)
- `samples/ambiguous_request/` - Engineer, Texas (with clarification)

Each sample includes:
- Original request and clarifications
- Complete market brief (JSON + Markdown)
- Run metadata and evidence references

## Testing

Run the test suite:
```bash
pytest tests/ -v
```

Run with coverage:
```bash
pytest tests/ --cov=src --cov-report=html
```

## Documentation

- **[Architecture](docs/architecture.md)**: Detailed graph structure, state schema, and design decisions
- **[Foundation](docs/foundation.md)**: Upstream repository selection and attribution
- **[Technical Write-up](docs/technical_writeup.md)**: One-page assessment summary
- **[Interview Guide](docs/interview_guide.md)**: Personal preparation notes (local only)

## Deployment

workstreet is deployed on Streamlit Community Cloud:

**🚀 [Live Application](https://workstreet.streamlit.app)** _(URL to be added after deployment)_

## Methodology

### Compensation Analysis
- Normalizes salaries to annual figures (monthly × 12, hourly × 2080)
- Uses midpoint for ranges
- Excludes missing/invalid values
- Reports median, 25th/75th percentiles
- Discloses salary coverage percentage

### Skills Analysis
- LLM extraction from job descriptions
- Alias normalization (e.g., JS → JavaScript, K8s → Kubernetes)
- Once-per-posting counting
- Aggregated across batches

### Confidence Scoring
- **High**: 50+ postings, strong data quality
- **Medium**: 20-49 postings or moderate gaps
- **Low**: <20 postings or significant limitations

### Hiring Outlook
- **Favourable**: Low competition, niche role
- **Competitive**: Moderate demand, balanced market
- **Hard to Fill**: High demand, specialized skills

## Limitations

- Job postings measure employer demand, not candidate supply
- API coverage limited to supported regions
- Salary disclosure varies by market and employer
- LLM extraction may miss nuanced skills
- Checkpoint persistence is in-memory (not durable across restarts)

## Project Structure

```
workstreet/
├── app.py                      # Streamlit UI entry point
├── src/
│   ├── config.py               # Environment and settings
│   ├── state.py                # Typed graph state
│   ├── schemas.py              # Pydantic models
│   ├── graph.py                # LangGraph StateGraph definition
│   ├── nodes/                  # Graph nodes
│   │   ├── intake.py
│   │   ├── clarification.py
│   │   ├── planning.py
│   │   ├── fetching.py
│   │   ├── analysis.py
│   │   └── reporting.py
│   ├── tools/                  # LangChain tools
│   │   └── jobs_api.py
│   ├── services/               # Business logic
│   │   ├── normalization.py
│   │   ├── deduplication.py
│   │   ├── salary_analysis.py
│   │   ├── skills_analysis.py
│   │   ├── confidence.py
│   │   ├── outlook.py
│   │   └── exporters.py
│   └── prompts/                # LLM prompts
├── tests/                      # Test suite
│   ├── unit/
│   └── integration/
├── samples/                    # Example runs
│   ├── clear_request/
│   └── ambiguous_request/
├── docs/                       # Documentation
├── .github/workflows/          # CI/CD
├── requirements.txt
└── README.md
```

## Attribution

This project uses patterns and concepts from the LangChain/LangGraph ecosystem:
- [LangChain Data Enrichment](https://github.com/langchain-ai/data-enrichment) - Research agent patterns
- LangGraph Official Documentation - StateGraph, human-in-the-loop patterns

All implementations are adapted and customized for talent market intelligence use case.

## License

MIT License - see [LICENSE](LICENSE) for details.

Third-party dependencies and their licenses are documented in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Development

**Code formatting**:
```bash
ruff format src/ tests/
```

**Linting**:
```bash
ruff check src/ tests/
```

**Type checking** (optional):
```bash
mypy src/
```

## Contributing

This is an individual technical assessment project. For questions or issues, please open a GitHub issue.

---

**workstreet** - Evidence-backed talent market intelligence.
