# Foundation and Attribution

## Repository Evaluation

This document records the foundational repository selection process for workstreet.

### Repositories Evaluated

1. **[langchain-ai/data-enrichment](https://github.com/langchain-ai/data-enrichment)**
   - **Commit**: Latest as of December 2024
   - **License**: MIT
   - **Relevance**: ⭐⭐⭐⭐⭐
   - **Strengths**:
     - LangGraph StateGraph with typed state
     - Web research agent pattern
     - Structured output validation (Pydantic)
     - Clean node separation
     - Human-readable graph structure
   - **Alignment**: Excellent match for research + structured output use case
   - **Complexity**: Lightweight and understandable

2. **[langchain-ai/simple-agent-template](https://github.com/langchain-ai/simple-agent-template)**
   - **Commit**: Latest as of December 2024
   - **License**: MIT
   - **Relevance**: ⭐⭐⭐
   - **Strengths**:
     - Minimal deployment-ready structure
     - Tool integration examples
     - LangGraph agent creation
   - **Limitations**: No explicit human-in-the-loop implementation, simpler than needed

3. **LangGraph Official Documentation**
   - **Source**: https://langchain-ai.github.io/langgraph/
   - **Relevance**: ⭐⭐⭐⭐⭐
   - **Strengths**:
     - Authoritative patterns for StateGraph
     - Human-in-the-loop with interrupt()/Command(resume=...)
     - Checkpointing and thread management
     - Conditional routing examples

### Selection Decision

**Selected Foundation**: Custom implementation using **LangChain Data Enrichment patterns** + **LangGraph Official Documentation patterns**

**Rationale**:
1. **Data Enrichment Repository** provides excellent research agent structure that aligns with workstreet's market intelligence use case
2. No single existing repository fully implements the assessment's specific requirements:
   - Mandatory clarification interrupt with actual graph pause/resume
   - Conditional search broadening with bounded retries
   - Batched job posting analysis
   - Talent market-specific logic (compensation, skills, outlook)
3. Building from verified LangGraph patterns ensures correctness and interview explainability
4. Lightweight structure keeps the codebase understandable and maintainable

### Components Reused

From **data-enrichment** patterns:
- StateGraph architecture with explicit nodes and edges
- Typed state using TypedDict
- Pydantic structured output generation
- Research workflow structure
- Tool-calling integration patterns

From **LangGraph documentation**:
- `interrupt()` for human-in-the-loop pauses
- `Command(resume=value)` for resumption
- `MemorySaver` checkpointing
- Conditional edge routing
- Thread ID management

### Original Implementation

The following are newly implemented for workstreet:
- Talent market-specific state schema
- Clarification assessment and question generation
- Jobs API tool (Adzuna integration)
- Search planning with title variants
- Deduplication and relevance filtering
- Search broadening logic with retry counter
- Compensation normalization and statistics
- Skills extraction with alias normalization
- Confidence scoring rules
- Hiring outlook heuristics
- Streamlit UI with interrupt handling
- Market intelligence reporting

### License Compliance

This project is released under the MIT License, compatible with:
- LangChain/LangGraph (MIT License)
- Referenced upstream repositories (MIT License)

All usage complies with applicable open-source licenses. Attribution is provided here and in THIRD_PARTY_NOTICES.md.

### Acknowledgments

workstreet is built on the excellent work of:
- LangChain/LangGraph team for the agent framework
- langchain-ai/data-enrichment for research agent patterns
- Adzuna for jobs data API
- Streamlit for the UI framework

This project adapts these foundations for talent market intelligence with original domain-specific logic.

---

**Last Updated**: December 12, 2024
