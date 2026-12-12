# workstreet.

**Know the market. Hire smarter.**

<div align="center">

[![Tests](https://github.com/rakinmohammedrafeeq/workstreet/workflows/Tests/badge.svg)](https://github.com/rakinmohammedrafeeq/workstreet/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%20|%203.11%20|%203.12%20|%203.13%20|%203.14%20|%203.15-blue.svg)](https://www.python.org/downloads/)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)

Evidence-backed talent market intelligence powered by human-in-the-loop agentic workflows.

**Watch on YouTube** · [Project walkthrough (2:38)](https://youtu.be/F-Z88_-kqkY) · [Agent demo (0:39)](https://youtu.be/C_mzu69Pq5c)

[Quick Start](#-quick-start) •
[Architecture](#-architecture) •
[Documentation](#-documentation) •
[Deployment](#-deployment) •
[Examples](#-examples)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Architecture](#-architecture)
  - [Graph Workflow](#graph-workflow)
  - [State Management](#state-management)
  - [Conditional Routing](#conditional-routing)
- [Quick Start](#-quick-start)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Configuration](#configuration)
  - [Running](#running)
- [Usage](#-usage)
  - [Example Requests](#example-requests)
  - [Sample Runs](#sample-runs)
- [Project Structure](#-project-structure)
- [Testing](#-testing)
- [Technology Stack](#-technology-stack)
- [Documentation](#-documentation)
- [Methodology](#-methodology)
  - [Compensation Analysis](#compensation-analysis)
  - [Skills Analysis](#skills-analysis)
  - [Confidence Scoring](#confidence-scoring)
- [Deployment](#-deployment)
- [Development](#-development)
- [Contributing](#-contributing)
- [License](#-license)
- [Acknowledgments](#-acknowledgments)

---

## 🎯 Overview

**workstreet** is an AI-powered talent market intelligence agent that transforms ambiguous hiring requests into actionable, evidence-backed market insights. Built with LangGraph, it analyzes real job postings to deliver:

- 📊 Market demand metrics
- 💰 Compensation benchmarks
- 🎯 Skill requirements
- 📈 Hiring outlook assessments

All insights include transparent confidence scoring and verifiable evidence references.

```mermaid
graph LR
    A[User Request] --> B{Clear or Ambiguous?}
    B -->|Clear| C[Search & Analyze]
    B -->|Ambiguous| D[Ask Questions]
    D --> E[User Answers]
    E --> C
    C --> F[Market Brief]
    F --> G[Insights + Evidence]
```

---

## ✨ Features

### Core Capabilities

- **🤖 Agentic Workflow**: LangGraph StateGraph with 8 explicit nodes and conditional routing
- **🔄 Human-in-the-Loop**: Real graph interrupts using `interrupt()` and `Command(resume=...)`
- **🛠️ Model-Driven Tool Calling**: LLM-controlled Adzuna API integration
- **🔍 Intelligent Search**: Automatic broadening with bounded retries (max 3 attempts)
- **📊 Batch Analysis**: Parallel processing for 100+ job postings
- **💰 Compensation Intelligence**: Deterministic salary statistics with percentiles
- **🎯 Skills Extraction**: LLM-powered with alias normalization (JS→JavaScript, K8s→Kubernetes)
- **📈 Confidence Scoring**: Evidence-based High/Medium/Low labels
- **🎲 Hiring Outlook**: Favourable/Competitive/Hard to Fill assessment
- **📄 Structured Reports**: Pydantic-validated JSON and Markdown exports

### Technical Highlights

```mermaid
graph TD
    A[Typed State] --> B[8 Graph Nodes]
    B --> C{Conditional Edges}
    C -->|Clarity| D[Clarify vs Plan]
    C -->|Sufficiency| E[Analyze vs Broaden]
    D --> F[Checkpointing]
    E --> F
    F --> G[Resume with Command]
```

---

## 🏗️ Architecture

### Graph Workflow

```mermaid
flowchart TD
    START([START]) --> assess[Assess Clarity]
    assess --> clarity{Is Clear?}
    
    clarity -->|Yes| plan[Plan Search]
    clarity -->|No| clarify[Clarify Request<br/>⏸️ INTERRUPT]
    
    clarify --> resume[Resume with Answers]
    resume --> plan
    
    plan --> execute[Execute Search<br/>🛠️ Tool Call]
    execute --> check{Sufficient<br/>Evidence?}
    
    check -->|Yes| analyze[Analyze Market<br/>📊 Batch LLM]
    check -->|No + Retries Left| broaden[Broaden Search]
    check -->|No + Max Retries| analyze
    
    broaden --> execute
    
    analyze --> report[Generate Report<br/>✅ Pydantic]
    report --> END([END])
    
    style clarify fill:#ff9999
    style execute fill:#99ccff
    style analyze fill:#99ff99
```

### State Management

The graph maintains typed state across all nodes using `TypedDict`:

<details>
<summary><b>View State Schema</b></summary>

```python
class GraphState(TypedDict):
    # Request understanding
    original_request: str
    canonical_role: str
    location: str
    country: str
    currency: str
    
    # Clarification flow
    is_ambiguous: bool
    clarification_questions: list[str]
    clarification_answers: dict[str, str]
    
    # Search execution
    search_plan: dict[str, Any]
    search_attempt: int  # 0-2 (max 3 rounds)
    title_variants: list[str]
    
    # Retrieved data
    raw_postings: list[dict]
    unique_postings: list[dict]
    duplicate_count: int
    
    # Analysis results
    demand_metrics: dict[str, Any]
    salary_stats: dict[str, Any]
    skills_data: dict[str, Any]
    
    # Final output
    market_brief: dict[str, Any]
    confidence_level: str
    hiring_outlook: str
```

</details>

### Conditional Routing

Two mandatory conditional edges control workflow:

```mermaid
graph LR
    A[Assess Clarity] --> B{Route 1}
    B -->|is_ambiguous=True| C[Clarify]
    B -->|is_ambiguous=False| D[Plan Search]
    
    E[Check Sufficiency] --> F{Route 2}
    F -->|sufficient=True| G[Analyze]
    F -->|insufficient + retries| H[Broaden]
    F -->|insufficient + max| G
```

**Full Architecture**: See [docs/architecture.md](docs/architecture.md)

---

## 🚀 Quick Start

> **📖 Detailed Guide**: See [QUICKSTART.md](QUICKSTART.md) for step-by-step instructions with troubleshooting.

### Prerequisites

- Python 3.10 or higher (Tested on 3.10, 3.11, 3.12, 3.13, 3.14, 3.15)
- Git
- API Keys:
  - [Google AI Studio](https://makersuite.google.com/app/apikey) (Gemini)
  - [Adzuna API](https://developer.adzuna.com/) (Job data)

### Installation

```bash
# Clone the repository
git clone https://github.com/rakinmohammedrafeeq/workstreet.git
cd workstreet

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

1. **Copy environment template**:
```bash
cp .env.example .env
```

2. **Edit `.env` with your API keys**:
```bash
GOOGLE_API_KEY=your_actual_gemini_key_here
ADZUNA_APP_ID=your_actual_adzuna_app_id
ADZUNA_APP_KEY=your_actual_adzuna_app_key
```

<details>
<summary><b>How to get API keys</b></summary>

**Google Gemini API Key:**
1. Go to https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key to `.env`

**Adzuna API Credentials:**
1. Register at https://developer.adzuna.com/
2. Create an application
3. Copy App ID and App Key to `.env`

</details>

### Running

```bash
streamlit run app.py
```

The application opens at `http://localhost:8501`

---

## 💡 Usage

### Example Requests

**Clear Request** (no clarification needed):
```
Data Analyst, Bangalore
```

**Ambiguous Request** (triggers clarification):
```
Engineer, Texas
```

The agent asks targeted questions:
- Which engineering discipline? (Software, Mechanical, Civil...)
- Which city/region in Texas?
- What seniority level?

### Sample Runs

Pre-generated examples in [`samples/`](samples/):

| Sample | Request | Clarification | Files |
|--------|---------|---------------|-------|
| [Clear Request](samples/clear_request/) | Data Analyst, Bangalore | No | 5 files |
| [Ambiguous Request](samples/ambiguous_request/) | Engineer, Texas | Yes | 6 files |

Each sample includes:
- `request.json` - Original input
- `brief.json` - Complete market brief
- `brief.md` - Human-readable report
- `run_metadata.json` - Execution details

**Generate fresh samples with real data**:
```bash
python scripts/generate_samples.py
```

---

## 📁 Project Structure

```
workstreet/
├── app.py                      # 🎨 Streamlit UI (866 lines)
├── src/
│   ├── config.py               # ⚙️ Configuration
│   ├── state.py                # 📦 Typed GraphState
│   ├── schemas.py              # ✅ Pydantic models (20+ schemas)
│   ├── graph.py                # 🔄 LangGraph StateGraph
│   ├── nodes/                  # 🔗 8 workflow nodes
│   │   ├── intake.py           #   • Request parsing
│   │   ├── clarity.py          #   • Ambiguity detection
│   │   ├── clarification.py    #   • HITL interrupt
│   │   ├── planning.py         #   • Search plan generation
│   │   ├── fetching.py         #   • API tool calling
│   │   ├── sufficiency.py      #   • Evidence check
│   │   ├── broadening.py       #   • Search expansion
│   │   ├── analysis.py         #   • Batch LLM analysis
│   │   └── reporting.py        #   • Report generation
│   ├── tools/
│   │   └── jobs_api.py         # 🛠️ Adzuna @tool
│   └── services/               # 🧮 Business logic
│       ├── normalization.py    #   • Posting normalization
│       ├── deduplication.py    #   • Duplicate removal
│       ├── salary_analysis.py  #   • Compensation stats
│       ├── skills_analysis.py  #   • Skill extraction
│       ├── confidence.py       #   • Evidence scoring
│       ├── outlook.py          #   • Hiring assessment
│       └── exporters.py        #   • JSON/Markdown export
├── tests/                      # ✅ 93 passing tests
│   ├── unit/                   #   • Service tests
│   ├── integration/            #   • Workflow tests
│   └── fixtures/               #   • Mock data
├── samples/                    # 📊 Example analyses
├── docs/                       # 📚 Documentation
│   ├── architecture.md         #   • Technical deep-dive
│   ├── technical_writeup.md    #   • One-page summary
│   └── foundation.md           #   • Attribution
└── scripts/
    └── generate_samples.py     # 🔧 Sample generator
```

---

## 🧪 Testing

### Run Tests

```bash
# All tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=src --cov-report=html

# Specific test file
pytest tests/unit/test_salary_analysis.py -v

# Integration tests only
pytest tests/integration/ -v
```

### Test Coverage

```mermaid
pie title Test Coverage by Module
    "Services (98-100%)" : 60
    "Graph Nodes (75%)" : 20
    "Tools (80%)" : 10
    "Integration (85%)" : 10
```

**Overall**: 93 tests passing, 75%+ coverage

**Critical modules**: 98-100% coverage
- `salary_analysis.py`
- `skills_analysis.py`
- `deduplication.py`
- `confidence.py`
- `outlook.py`

---

## 🔧 Technology Stack

```mermaid
graph LR
    A[LangGraph] --> B[State Machine]
    C[LangChain] --> D[Tool Calling]
    E[Gemini] --> F[LLM Processing]
    G[Adzuna] --> H[Job Data]
    I[Streamlit] --> J[UI]
    K[Pydantic] --> L[Validation]
    
    B --> M[workstreet]
    D --> M
    F --> M
    H --> M
    J --> M
    L --> M
```

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Agent Framework** | LangGraph | 0.2.60 | StateGraph, HITL |
| **LLM Integration** | LangChain | 0.3.13 | Tool calling, chains |
| **LLM Provider** | Google Gemini | via langchain-google-genai 2.0.9 | Text generation |
| **Jobs API** | Adzuna | REST API | Live job data |
| **UI Framework** | Streamlit | 1.41.1 | Web interface |
| **Validation** | Pydantic | 2.10.6 | Structured output |
| **HTTP Client** | HTTPX | 0.28.1 | API requests |
| **Testing** | Pytest | 8.3.4 | Test suite |
| **Code Quality** | Ruff | 0.8.5 | Linting/formatting |
| **Visualization** | Plotly | 5.24.1 | Charts |

---

## 📚 Documentation

Comprehensive guides available in [`docs/`](docs/):

| Document | Description |
|----------|-------------|
| [Architecture](docs/architecture.md) | Graph structure, state schema, design decisions |
| [Technical Write-up](docs/technical_writeup.md) | One-page assessment summary (750 words) |
| [Foundation](docs/foundation.md) | Repository evaluation and attribution |
| [Interview Guide](docs/interview_guide.md) | Personal preparation notes (local only) |

---

## 📊 Methodology

### Compensation Analysis

```mermaid
flowchart TD
    A[Raw Salaries] --> B{Normalize Period}
    B -->|Monthly| C[Multiply by 12]
    B -->|Hourly| D[Multiply by 2080]
    B -->|Annual| E[Use as-is]
    
    C --> F[Annual Salaries]
    D --> F
    E --> F
    
    F --> G{Handle Range}
    G -->|Min & Max| H[Calculate Midpoint]
    G -->|Single Value| I[Use Value]
    
    H --> J[Filter Valid]
    I --> J
    
    J --> K[Calculate Statistics]
    K --> L[Median]
    K --> M[25th Percentile]
    K --> N[75th Percentile]
    K --> O[Disclosure %]
```

**Process**:
1. Normalize to annual figures:
   - Monthly: `salary × 12`
   - Hourly: `salary × 2080` (40 hrs/week × 52 weeks)
2. Use range midpoint: `(min + max) / 2`
3. Exclude missing/invalid values
4. Calculate with Python `statistics` module (not LLM)
5. Report disclosure percentage

**Output**:
- Median annual compensation
- 25th and 75th percentiles
- Middle 50% range
- Salary disclosure coverage

### Skills Analysis

```mermaid
flowchart LR
    A[Job Descriptions] --> B[LLM Extraction]
    B --> C[Per-Posting Skills]
    C --> D[Normalize Aliases]
    D --> E[Count Once Per Job]
    E --> F[Aggregate Across Batches]
    F --> G[Top Skills Ranking]
```

**Alias Normalization**:
- `JS` → `JavaScript`
- `K8s` → `Kubernetes`
- `Postgres` → `PostgreSQL`
- `AWS` → `Amazon Web Services`

**Counting**: Each skill counted once per posting (no double-counting across batches)

### Confidence Scoring

Evidence-based thresholds (not LLM judgment):

| Level | Criteria |
|-------|----------|
| **High** | ≥50 unique postings + good data quality |
| **Medium** | 20-49 postings OR moderate gaps |
| **Low** | <20 postings OR significant limitations |

Every insight includes:
- Finding
- Confidence label
- Supporting posting count
- Evidence IDs
- Limitations (if any)

---

## 🌐 Deployment

> **📖 Full Deployment Guide**: See [DEPLOYMENT.md](DEPLOYMENT.md) for all platforms (Streamlit Cloud, Docker, Heroku, Railway, AWS).

### Streamlit Community Cloud (Recommended)

**Steps**:
1. Go to [share.streamlit.io](https://share.streamlit.io/)
2. Connect GitHub account
3. Select: `rakinmohammedrafeeq/workstreet`
4. Main file: `app.py`
5. Add secrets:
   ```
   GOOGLE_API_KEY = "your-key"
   ADZUNA_APP_ID = "your-id"
   ADZUNA_APP_KEY = "your-key"
   ```
6. Deploy

**Live URL**: _(To be added after deployment)_

### Local Development

```bash
streamlit run app.py --server.port 8501
```

---

## 🛠️ Development

### Code Quality

```bash
# Format code
ruff format src/ tests/

# Lint
ruff check src/ tests/

# Fix auto-fixable issues
ruff check --fix src/ tests/
```

### Pre-commit Checks

The repository includes GitHub Actions CI:
- Runs on every push/PR
- Executes: `ruff check` + `pytest`
- Badge shows current status

### Adding Features

1. Create feature branch
2. Implement with tests
3. Run quality checks
4. Commit with conventional message
5. Open PR to main

---

## 🤝 Contributing

This is an individual technical assessment project. 

**Submission Checklist**: See [SUBMISSION_CHECKLIST.md](SUBMISSION_CHECKLIST.md) for pre-submission requirements.

**Questions or Issues**: https://github.com/rakinmohammedrafeeq/workstreet/issues

---

## 📜 License

MIT License - see [LICENSE](LICENSE) for details.

**Copyright © 2026 workstreet contributors**

Third-party dependencies: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)

---

## 🙏 Acknowledgments

Built using:
- **LangChain/LangGraph** - Agentic workflow framework
- **Google Gemini** - LLM capabilities
- **Adzuna** - Jobs data API
- **Streamlit** - UI framework

This project demonstrates original implementation of talent market intelligence using well-documented tools and patterns from the LangGraph ecosystem.

---

<div align="center">

**workstreet** - Evidence-backed talent market intelligence.

Made with ❤️ for the Joveo AI Enablement Internship Assessment

[⬆ Back to Top](#workstreet)

</div>
