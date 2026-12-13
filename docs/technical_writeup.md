# Workstreet · Talent Market Scout

Rakin Mohammed Rafeeq · [Live app](https://workstreet.streamlit.app/) · [Source](https://github.com/rakinmohammedrafeeq/workstreet)

## Architecture

I chose LangGraph because the workflow needs to pause for human input, preserve state across steps and repeat searches when evidence is insufficient. Streamlit passes the request to a StateGraph. Its typed state keeps the request, answers, search plan, unique postings and analysis together.

```mermaid
flowchart LR
    A{Clear?} -->|Yes| B[Plan]
    A -->|No| C[Clarify]
    C -->|Resume| B
    B --> D[Fetch jobs]
    D -->|Retry| E[Widen<br/>window]
    E --> D
    D -->|Enough jobs<br/>or limit hit| F[Analyse]
    F --> G[Write brief]
```

Gemini proposes titles and calls a LangChain tool to search Adzuna in the selected market. With fewer than 20 unique postings, the graph can widen the time window twice. It retains earlier listings and removes duplicates by ID and by title, employer and location.

## Human review

For “Engineer, Texas”, the graph pauses with interrupt() to ask about discipline, location and seniority. An in-memory checkpoint preserves the thread. Command(resume=...) passes the answers back to that thread. A clear request skips the form.

## Evidence and limitations

Gemini extracts skills in batches. Python counts each skill once per posting and calculates salary statistics from disclosed pay, excluding provider estimates. A Pydantic model structures the findings for JSON and Markdown. A small salary sample can make the pay estimate less reliable than the demand count.

Search results reflect one provider’s coverage. Similar ads can represent separate openings, and a broad title can bring in unrelated roles. The hiring outlook is a heuristic based on postings, not a count of available candidates. An app restart loses in-memory checkpoints.

## Next steps

I would add persistent checkpoints, show which results were excluded as irrelevant and test confidence thresholds against completed hiring campaigns.
