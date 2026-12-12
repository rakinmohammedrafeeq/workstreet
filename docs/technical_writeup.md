# Workstreet · Talent Market Scout

Rakin Mohammed Rafeeq · [Live app](https://workstreet.streamlit.app/) · [Source](https://github.com/rakinmohammedrafeeq/workstreet)

## Architecture

A recruiter can ask for an engineer in Texas without knowing which details matter. Workstreet narrows that request before comparing jobs. The Streamlit interface passes the request to a LangGraph StateGraph. Typed state keeps the original request, answers, plan, unique postings and analysis together. Two conditional edges decide whether to ask for clarification and whether to expand the search.

Gemini proposes job titles and calls a LangChain tool for Adzuna. The tool keeps the search within the chosen market. If fewer than 20 unique postings are found, the graph can widen the time window twice. It retains earlier listings and removes duplicates by ID and by title, employer and location.

## Human review

For “Engineer, Texas”, the graph pauses with interrupt() to ask about discipline, location and seniority. An in-memory checkpoint preserves the thread. Command(resume=...) passes the answers back to that thread. A clear request skips the form.

## Evidence and limitations

Gemini extracts skills in batches. Python counts each skill once per posting and calculates salary statistics from disclosed pay, excluding provider estimates. A Pydantic model structures the findings for JSON and Markdown. A small salary sample can make the pay estimate less reliable than the demand count.

Search results reflect one provider’s coverage. Similar ads can represent separate openings, and a broad title can bring in unrelated roles. The hiring outlook is a heuristic based on postings, not a count of available candidates. An app restart loses in-memory checkpoints.

## Next steps

I would add persistent checkpoints, show which results were excluded as irrelevant and test confidence thresholds against completed hiring campaigns.
