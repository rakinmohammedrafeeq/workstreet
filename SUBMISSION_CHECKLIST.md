# Workstreet project checklist

Sample runs recorded on 12 December 2026

[Open Workstreet](https://workstreet.streamlit.app/) · [Project overview](README.md) · [Setup instructions](QUICKSTART.md)

## Project links

- [x] Deployed Streamlit app — [https://workstreet.streamlit.app/](https://workstreet.streamlit.app/)
- [x] [Public source repository](https://github.com/rakinmohammedrafeeq/workstreet)
- [x] [Technical write-up](docs/technical_writeup.md)
- [x] [Project walkthrough on YouTube](https://youtu.be/F-Z88_-kqkY) (2:38)
- [x] [End-to-end agent demo on YouTube](https://youtu.be/C_mzu69Pq5c) (0:39)
- [x] [Sample runs and exported reports](samples/README.md)

## Recorded runs

Both requests used the deployed app on 12 December 2026. Each cleared the 20-posting threshold in one search round. Live results will change.

| Request | Returned | Duplicates removed | Unique | Disclosed pay | Outputs |
| --- | ---: | ---: | ---: | ---: | --- |
| [Data Analyst, Bangalore](samples/clear_request/request.json) | 167 | 6 | 161 | 8 | [Report](samples/clear_request/brief.md) · [JSON](samples/clear_request/brief.json) · [Run details](samples/clear_request/run_metadata.json) |
| [Engineer, Texas](samples/ambiguous_request/request.json) | 193 | 9 | 184 | 37 | [Report](samples/ambiguous_request/brief.md) · [JSON](samples/ambiguous_request/brief.json) · [Run details](samples/ambiguous_request/run_metadata.json) |

The Bangalore request went straight to planning. The Texas request paused for [three answers](samples/ambiguous_request/clarifications.json) and resumed on the same thread for a mid-level software engineer in Austin, Texas.

## Implementation checks

- [x] [Seven graph nodes and two routing decisions](src/graph.py) handle clarification and search broadening.
- [x] [Human clarification](src/nodes/clarification.py) pauses the graph until the user responds in the [Streamlit app](app.py).
- [x] [Search execution](src/nodes/fetching.py) calls the [Adzuna tool](src/tools/jobs_api.py).
- [x] [Deduplication](src/services/deduplication.py), [salary analysis](src/services/salary_analysis.py) and [skills analysis](src/services/skills_analysis.py) feed the [market brief](src/nodes/reporting.py).
- [x] [Export helpers](src/services/exporters.py) produce JSON and Markdown.

## Reproducing the checks

Follow the [local setup guide](QUICKSTART.md), then run these commands from the repository root.

```bash
python -m pytest tests --cov=src --cov-report=term
ruff check src tests
ruff format --check src tests
```

To repeat the two paths, enter the requests above in the [live app](https://workstreet.streamlit.app/). Compare the clarification behaviour and output fields with the saved reports. Exact counts depend on current listings.

## Limits

Adzuna is the only jobs source. Salary figures depend on disclosed pay, which was available in just 8 of 161 Bangalore postings. Checkpoints live in memory, so a server restart can interrupt a paused run.

[Architecture](docs/architecture.md) · [Deployment guide](DEPLOYMENT.md) · [Back to the README](README.md)
