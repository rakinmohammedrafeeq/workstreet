# Technical Assessment Summary: workstreet

**Candidate**: Rakin Mohammed Rafeeq  
**Project**: Talent Market Scout Agent  
**Date**: December 2026

---

## Project Overview

workstreet is an AI-powered talent market intelligence agent built with LangGraph that transforms ambiguous hiring requests into evidence-backed market insights. The system analyzes live job postings from the Adzuna API to deliver actionable intelligence on market demand, compensation trends, and skill requirements—complete with confidence scoring and transparent evidence references.

The application addresses a real-world challenge for customer success managers: making data-driven hiring decisions without manually sifting through hundreds of job postings. By leveraging agentic workflows with human-in-the-loop clarification, workstreet ensures high-quality inputs while maintaining autonomous execution for the research and analysis phases.

---

## Architecture Highlights

**LangGraph StateGraph**: The core workflow is implemented as a directed graph with 8 nodes, 2 conditional routing functions, and typed state (TypedDict). This architecture provides explicit control flow, debuggable execution paths, and seamless checkpointing for interrupt/resume patterns.

**Human-in-the-Loop Clarification**: When requests are ambiguous (e.g., "Engineer, Texas"), the agent triggers a graph interrupt using `interrupt()`, asks 1-3 targeted questions, and resumes with `Command(resume=answers)`. State is preserved via LangGraph's MemorySaver checkpointer, enabling seamless continuation after user input.

**Model-Driven Tool Calling**: Job search is implemented as a LangChain tool bound to the LLM. The model decides when and how to invoke the Adzuna API based on the search plan, handling title variants, location parsing, and parameter construction autonomously.

**Batch Processing with Parallel Analysis**: Large datasets (100+ postings) are processed in batches of 50 to prevent token limit errors. Each batch undergoes LLM-powered skill extraction with alias normalization, while salary statistics are calculated deterministically (median, 25th/75th percentiles) to ensure reproducibility.

---

## Human-in-the-Loop Implementation

The clarification flow demonstrates a production-ready interrupt pattern:

1. **Ambiguity Detection**: The `assess_clarity` node uses an LLM with structured output (Pydantic `ClarityAssessment`) to evaluate missing information and generate targeted questions.

2. **Graph Interrupt**: When ambiguity is detected, `clarify_request` calls `interrupt(value=questions)`, pausing execution and returning control to the Streamlit UI. The state is checkpointed with a unique thread ID.

3. **User Interaction**: The UI presents questions to the user, collects answers, and stores them in a dictionary keyed by question topic.

4. **Resumption**: The application calls `app.invoke(None, config={...}, command=Command(resume=answers))`, merging the answers into the state and continuing from the `clarify_request → plan_search` edge.

This pattern avoids the brittle "assume and proceed" antipattern, ensuring searches are based on validated requirements rather than LLM hallucinations.

---

## Key Technical Decisions

**Pydantic-Validated Outputs**: All LLM responses use structured output with Pydantic schemas (`ClarityAssessment`, `SearchPlan`, `MarketBrief`). This eliminates parsing errors, enforces type safety, and enables reliable downstream processing.

**Bounded Search Retries**: Search broadening is capped at 2 attempts to prevent infinite loops. If sufficient postings aren't found after retries, the agent proceeds with available data and discloses low confidence in the report.

**Deterministic Salary Calculations**: Compensation statistics are computed mathematically (not LLM-estimated) to ensure reproducibility and auditability. The system normalizes mixed salary periods (monthly, hourly) to annual figures and handles ranges using midpoints.

**Evidence-Backed Confidence Scoring**: Confidence levels (High/Medium/Low) are calculated based on posting count and data quality, not LLM judgment. Each insight includes supporting posting IDs, enabling stakeholders to audit the evidence.

---

## Failure Modes and Mitigations

**Insufficient Postings**: If initial searches yield <20 postings, the agent broadens parameters (extends date range, relaxes location) up to 2 times. If still insufficient, it proceeds with low confidence and transparent limitations disclosure.

**API Failures**: HTTP errors are caught, logged in `state["api_errors"]`, and surfaced in the report's warnings section. Partial results are analyzed rather than failing the entire workflow.

**LLM Output Validation Failures**: Pydantic validation catches malformed responses. The system retries with relaxed schemas or defaults (e.g., "Unknown" for missing fields) rather than crashing.

**Ambiguous Resume Logic**: If a user provides incomplete clarification answers, the agent records assumptions (e.g., "Assuming mid-level if not specified") and proceeds, documenting the gap in the metadata.

---

## Future Improvements

**Persistent Checkpointing**: Replace `MemorySaver` with `PostgresSaver` to enable durable state across restarts and multi-instance deployments. This would support session resumption after server restarts or load balancer failovers.

**Asynchronous Batch Processing**: Implement parallel LLM calls using `asyncio` to reduce batch analysis time from ~20s to ~5s for 100 postings, significantly improving user experience.

**Comparative Analysis**: Extend the graph to support multi-location or time-series comparisons (e.g., "Data Analyst: Bangalore vs. Hyderabad" or "Software Engineer demand: Jan 2024 vs. Dec 2024").

**Advanced Skill Taxonomy**: Integrate a structured skills ontology (e.g., ESCO, O*NET) for more robust skill normalization beyond simple alias mapping, enabling semantic grouping (e.g., "Python" → "Programming Languages").

---

## Conclusion

workstreet demonstrates a production-ready agentic workflow with explicit control flow, robust error handling, and transparent evidence. The human-in-the-loop pattern showcases LangGraph's interrupt/resume capabilities, while the batch processing and Pydantic validation ensure scalability and reliability. The implementation is interview-ready, with clear architectural decisions, documented tradeoffs, and a maintainable codebase structure.

---

**Lines of Code**: ~2,500 (excluding tests)  
**Test Coverage**: 75%+ (unit + integration)  
**Execution Time**: 30-60 seconds (depending on API latency)  
**Dependencies**: LangChain, LangGraph, Streamlit, Pydantic, httpx

**Repository**: [github.com/rakinmohammedrafeeq/workstreet](https://github.com/rakinmohammedrafeeq/workstreet)
