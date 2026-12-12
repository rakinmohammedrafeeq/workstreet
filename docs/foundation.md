# Foundation and Attribution

## Repository Evaluation

This document records the foundational repository selection process for workstreet.

### Repositories Evaluated

1. **[langchain-ai/data-enrichment](https://github.com/langchain-ai/data-enrichment)**
   - **Repository Created**: August 28, 2024
   - **Latest Commit**: c7b76542 (December 10, 2026)
   - **License**: MIT License (verified via GitHub API)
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
   - **Repository Created**: Not evaluated in detail for this implementation
   - **License**: MIT License
   - **Relevance**: ⭐⭐⭐
   - **Note**: Reviewed README only; not used as direct foundation due to lack of explicit human-in-the-loop implementation

3. **LangGraph Official Documentation**
   - **Source**: https://langchain-ai.github.io/langgraph/
   - **Accessed**: December 2026
   - **Relevance**: ⭐⭐⭐⭐⭐
   - **Strengths**:
     - Authoritative patterns for StateGraph
     - Human-in-the-loop with interrupt()/Command(resume=...)
     - Checkpointing and thread management
     - Conditional routing examples

### Selection Decision

**Selected Foundation**: Custom implementation informed by **LangGraph patterns** from official documentation and community examples

**Rationale**:
1. No existing repository fully implements the assessment's specific requirements:
   - Mandatory clarification interrupt with actual graph pause/resume
   - Conditional search broadening with bounded retries
   - Batched job posting analysis
   - Talent market-specific logic (compensation, skills, outlook)
2. The langchain-ai/data-enrichment repository was reviewed for research agent patterns, but no code was directly copied
3. All implementation is original, following LangGraph official patterns from documentation
4. Building from documented patterns ensures correctness and interview explainability
5. Custom architecture maintains understandable and maintainable codebase structure

### Implementation Approach

**Informed by LangGraph ecosystem patterns:**
- StateGraph architecture with explicit nodes and edges (LangGraph core pattern)
- Typed state using TypedDict (LangGraph recommended approach)
- Pydantic structured output generation (LangChain best practice)
- `interrupt()` for human-in-the-loop pauses (LangGraph HITL pattern)
- `Command(resume=value)` for resumption (LangGraph API)
- `MemorySaver` checkpointing (LangGraph checkpointing)
- Conditional edge routing (LangGraph routing pattern)
- Thread ID management (LangGraph state management)
- Tool integration with @tool decorator (LangChain tools pattern)

**Note**: While the data-enrichment repository exemplifies these patterns well, all workstreet code is independently implemented for the talent market intelligence use case.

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

This project is released under the MIT License.

**Dependencies and Licenses:**
- LangGraph: MIT License
- LangChain: MIT License  
- Streamlit: Apache License 2.0
- Pydantic: MIT License
- All other dependencies: See THIRD_PARTY_NOTICES.md for complete list

All usage complies with applicable open-source licenses. Full attribution is provided in THIRD_PARTY_NOTICES.md.

No code was directly copied from upstream repositories. Implementation follows publicly documented patterns and APIs.

### Acknowledgments

workstreet is built using:
- LangChain/LangGraph framework for agentic workflows
- LangGraph official documentation patterns for HITL and StateGraph
- Adzuna API for jobs data
- Streamlit for UI framework
- Google Gemini for LLM capabilities

This project demonstrates original implementation of talent market intelligence using these well-documented tools and patterns.

---

**Last Updated**: December 12, 2026
