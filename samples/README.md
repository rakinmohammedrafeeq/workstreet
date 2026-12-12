# Workstreet sample runs

Both reports were generated on 12 December 2026 in the deployed Streamlit app using Gemini and Adzuna. The two searches followed different paths through the graph.

| Request | Clarification | Unique listings | Disclosed pay | Reports |
| --- | --- | ---: | ---: | --- |
| [Data Analyst, Bangalore](clear_request/) | None | 161 | 8 | [Markdown](clear_request/brief.md) · [JSON](clear_request/brief.json) |
| [Engineer, Texas](ambiguous_request/) | [Three questions](ambiguous_request/clarifications.json) | 184 | 37 | [Markdown](ambiguous_request/brief.md) · [JSON](ambiguous_request/brief.json) |

The second search resumed with a mid-level software engineering role in Austin. Both searches passed the 20-posting threshold in the first round. The JSON files include posting IDs for each insight. The salary estimates cover only listings with disclosed pay. Treat them cautiously, especially for Bangalore.

To generate new reports, configure the credentials described in the [setup guide](../README.md) and run `python scripts/generate_samples.py` from the repository root. Live results change as postings expire or new jobs appear.
