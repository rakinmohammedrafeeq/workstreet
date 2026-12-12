"""workstreet - Market Intelligence Dashboard

Streamlit UI for evidence-backed talent market intelligence.
"""

from datetime import datetime
from html import escape
from uuid import uuid4

import plotly.express as px
import streamlit as st
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from src.config import config
from src.graph import build_graph
from src.schemas import MarketBrief

# Page configuration
st.set_page_config(
    page_title="workstreet. - Market Intelligence",
    page_icon="📊",
    layout="wide",
)

# Custom CSS for professional styling
st.markdown(
    """
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    .tagline {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: rgba(120, 140, 165, 0.12);
        color: inherit;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .stMetric {
        background: rgba(120, 140, 165, 0.12);
        color: inherit;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def initialize_session_state():
    """Initialize all session state variables."""
    if "graph" not in st.session_state:
        st.session_state.graph = None
    if "checkpointer" not in st.session_state:
        st.session_state.checkpointer = MemorySaver()
    if "thread_id" not in st.session_state:
        st.session_state.thread_id = None
    if "config" not in st.session_state:
        st.session_state.config = None
    if "paused_for_clarification" not in st.session_state:
        st.session_state.paused_for_clarification = False
    if "questions" not in st.session_state:
        st.session_state.questions = []
    if "state" not in st.session_state:
        st.session_state.state = None
    if "market_brief" not in st.session_state:
        st.session_state.market_brief = None
    if "current_node" not in st.session_state:
        st.session_state.current_node = None
    if "processing" not in st.session_state:
        st.session_state.processing = False


def check_credentials():
    """Check if required credentials are configured.

    Returns:
        bool: True if all credentials are present
    """
    missing = config.validate()
    if missing:
        st.error("⚠️ Missing required API credentials")
        st.write("Please add the following to your `.env` file:")
        for key in missing:
            st.code(f"{key}=your_key_here")
        st.info(
            "Copy `.env.example` to `.env` and fill in your credentials. "
            "See README.md for instructions on obtaining API keys."
        )
        return False
    return True


def get_confidence_color(confidence: str) -> str:
    """Get color for confidence level.

    Args:
        confidence: Confidence level string

    Returns:
        Color code
    """
    color_map = {
        "High": "#28a745",  # Green
        "Medium": "#ffc107",  # Yellow/Amber
        "Low": "#dc3545",  # Red
    }
    return color_map.get(confidence, "#6c757d")


def get_outlook_icon(outlook: str) -> str:
    """Get icon for hiring outlook.

    Args:
        outlook: Hiring outlook string

    Returns:
        Emoji icon
    """
    icon_map = {
        "Favourable": "✅",
        "Competitive": "⚖️",
        "Hard to fill": "🔥",
    }
    return icon_map.get(outlook, "📊")


def format_salary(value: float | None, currency: str) -> str:
    """Format salary value with currency.

    Args:
        value: Salary value
        currency: Currency code

    Returns:
        Formatted string
    """
    if value is None:
        return "N/A"

    # Currency symbols
    symbols = {
        "USD": "$",
        "GBP": "£",
        "EUR": "€",
        "INR": "₹",
    }
    symbol = symbols.get(currency, currency)

    # Format with thousands separator
    if value >= 1000:
        return f"{symbol}{value:,.0f}"
    return f"{symbol}{value:.0f}"


def render_header():
    """Render application header."""
    st.markdown('<div class="main-header">workstreet.</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="tagline">Know the market. Hire smarter.</div>',
        unsafe_allow_html=True,
    )


def render_request_form():
    """Render the request intake form in sidebar.

    Returns:
        tuple: (request_text, currency, submitted)
    """
    with st.sidebar:
        st.header("📝 New Research Request")

        request_text = st.text_area(
            "Hiring Request",
            placeholder="e.g., Data Analyst, Bangalore\nSoftware Engineer, London\nProduct Manager, New York",
            help="Describe the role and location you're hiring for",
            height=100,
        )

        currency = st.selectbox(
            "Currency",
            options=["USD", "GBP", "EUR", "INR"],
            help="Preferred currency for salary reporting",
        )

        submitted = st.button("🚀 Start Research", type="primary", use_container_width=True)

        if submitted and not request_text.strip():
            st.error("Please enter a hiring request")
            return None, None, False

        return request_text, currency, submitted


def render_clarification_form(questions: list[str]):
    """Render clarification question form.

    Args:
        questions: List of questions to ask

    Returns:
        dict: Answers dictionary if submitted, None otherwise
    """
    st.info("🤔 I need a few clarifications to provide accurate market intelligence:")

    answers = {}
    for i, question in enumerate(questions):
        answer = st.text_input(
            question,
            key=f"clarification_{st.session_state.thread_id}_{i}",
            placeholder="Your answer...",
        )
        answers[question] = answer

    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("Submit Answers", type="primary"):
            # Check all answers are filled
            if all(answers.values()):
                return answers
            else:
                st.error("Please answer all questions")
                return None

    return None


def render_progress(state: dict):
    """Render progress information.

    Args:
        state: Current graph state
    """
    # Determine current phase
    if st.session_state.current_node:
        node_labels = {
            "assess_clarity": "Assessing clarity...",
            "clarify_request": "Waiting for clarification...",
            "plan_search": "Planning search...",
            "execute_search": "Fetching postings...",
            "check_sufficiency": "Checking data sufficiency...",
            "broaden_search": "Broadening search...",
            "analyze_market": "Analyzing market...",
            "generate_report": "Generating report...",
        }

        current_label = node_labels.get(
            st.session_state.current_node,
            f"Processing: {st.session_state.current_node}",
        )

        # Show search attempt if relevant
        search_attempt = state.get("search_attempt", 0)
        if search_attempt > 0 and st.session_state.current_node in [
            "execute_search",
            "broaden_search",
        ]:
            current_label += f" (attempt {search_attempt + 1}/3)"

        st.info(f"⏳ {current_label}")


def render_market_dashboard(brief: MarketBrief, state: dict):
    """Render the complete market intelligence dashboard.

    Args:
        brief: Market brief data
        state: Graph state with raw data
    """
    # Summary card
    st.markdown("### 📋 Executive Summary")
    st.markdown(
        f'<div class="metric-card">{escape(brief.summary)}</div>',
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # Key metrics row
    st.markdown("### 📊 Key Metrics")
    col1, col2, col3 = st.columns(3)

    with col1:
        posting_count = brief.metadata.relevant_posting_count
        st.metric(
            "Job Postings",
            f"{posting_count:,}",
            help="Number of relevant postings analyzed",
        )

    with col2:
        # Get median salary if available
        salary_stats = state.get("salary_stats", {})
        median_salary = salary_stats.get("median")
        currency = (
            brief.metadata.search_plan.get("currency", "USD")
            if hasattr(brief.metadata, "search_plan")
            else state.get("currency", "USD")
        )

        if median_salary:
            salary_display = format_salary(median_salary, currency)
            st.metric("Median Salary", salary_display, help="Median annual salary")
        else:
            st.metric(
                "Median Salary",
                "Insufficient data",
                help="Not enough salary data available",
            )

    with col3:
        confidence = brief.demand_insight.confidence.value
        color = get_confidence_color(confidence)
        st.markdown(
            f"""
            <div style="text-align: center;">
                <div style="color: #666; font-size: 0.875rem; margin-bottom: 0.5rem;">Data Confidence</div>
                <div style="color: {color}; font-size: 1.875rem; font-weight: 600;">{confidence}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # Hiring outlook
    st.markdown("### 🎯 Hiring Outlook")
    col1, col2 = st.columns([1, 5])

    with col1:
        icon = get_outlook_icon(brief.hiring_outlook.value)
        st.markdown(
            f'<div style="font-size: 3rem; text-align: center;">{icon}</div>',
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(f"**{brief.hiring_outlook.value}**")
        st.write(brief.outlook_reason)

    st.markdown("---")

    # Two column layout for skills and compensation
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🛠️ Top Skills")
        if brief.top_skills:
            # Prepare data for chart
            top_10_skills = brief.top_skills[:10]
            skill_names = [s.skill for s in top_10_skills]
            skill_counts = [s.count for s in top_10_skills]

            # Create horizontal bar chart
            fig = px.bar(
                x=skill_counts,
                y=skill_names,
                orientation="h",
                labels={"x": "Frequency", "y": "Skill"},
                color=skill_counts,
                color_continuous_scale="Blues",
            )
            fig.update_layout(
                showlegend=False,
                height=400,
                margin={"l": 0, "r": 0, "t": 20, "b": 0},
                yaxis={"autorange": "reversed"},
            )
            fig.update_traces(
                hovertemplate="<b>%{y}</b><br>Mentioned in %{x} postings<extra></extra>"
            )

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No skill data available")

    with col2:
        st.markdown("### 💰 Compensation Insight")

        if median_salary:
            # Display salary statistics
            p25 = salary_stats.get("p25")
            p75 = salary_stats.get("p75")
            coverage = brief.metadata.salary_coverage_percent

            if p25 and p75:
                st.metric("25th Percentile", format_salary(p25, currency))
                st.metric("75th Percentile", format_salary(p75, currency))

            if coverage is not None:
                st.metric(
                    "Salary Disclosure",
                    f"{coverage:.0f}%",
                    help="Percentage of postings with salary info",
                )

            st.markdown("---")
            st.write(brief.compensation_insight.finding)

            if brief.compensation_insight.limitations:
                st.caption(f"⚠️ {brief.compensation_insight.limitations}")
        else:
            st.info(brief.compensation_insight.finding)
            if brief.compensation_insight.limitations:
                st.caption(f"⚠️ {brief.compensation_insight.limitations}")

    st.markdown("---")

    # Insights section
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📈 Demand Insight")
        st.write(brief.demand_insight.finding)
        st.caption(
            f"Based on {brief.demand_insight.supporting_count} postings "
            f"(Confidence: {brief.demand_insight.confidence.value})"
        )
        if brief.demand_insight.limitations:
            st.caption(f"⚠️ {brief.demand_insight.limitations}")

    with col2:
        st.markdown("### 🔍 Skills Insight")
        st.write(brief.skills_insight.finding)
        st.caption(
            f"Based on {brief.skills_insight.supporting_count} postings "
            f"(Confidence: {brief.skills_insight.confidence.value})"
        )

    st.markdown("---")

    # Top employers
    st.markdown("### 🏢 Top Employers")
    if brief.top_employers:
        # Create DataFrame for display
        employer_data = []
        for employer, count in brief.top_employers[:10]:
            employer_data.append({"Employer": employer, "Open Positions": count})

        st.dataframe(employer_data, use_container_width=True, hide_index=True)
    else:
        st.info("No employer data available")

    st.markdown("---")

    # Recommendations
    st.markdown("### 💡 Recommendations")
    rec = brief.recommendations

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Suggested Job Title:**")
        st.write(rec.suggested_title)

    with col2:
        if rec.salary_band:
            st.markdown("**Suggested Salary Band:**")
            st.write(rec.salary_band)

    if rec.top_skills:
        st.markdown("**Key Skills to Emphasize:**")
        st.write(", ".join(rec.top_skills))

    st.markdown("---")

    # Evidence explorer
    with st.expander("🔎 Evidence Explorer - View Job Postings"):
        postings = state.get("unique_postings", [])
        if postings:
            st.write(f"Showing {min(50, len(postings))} of {len(postings)} job postings:")

            for i, posting in enumerate(postings[:50], 1):  # Limit to first 50
                st.markdown(f"**{i}. {posting.get('title', 'N/A')}**")

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.caption(f"🏢 {posting.get('employer', 'N/A')}")
                with col2:
                    st.caption(f"📍 {posting.get('location', 'N/A')}")
                with col3:
                    # Show salary if available
                    salary_min = posting.get("salary_min")
                    salary_max = posting.get("salary_max")
                    salary_currency = posting.get("salary_currency", currency)

                    if posting.get("is_predicted_salary"):
                        st.caption("Estimated pay excluded")
                    elif salary_min and salary_max:
                        salary_str = f"{format_salary(salary_min, salary_currency)} - {format_salary(salary_max, salary_currency)}"
                        st.caption(f"💰 {salary_str}")
                    elif salary_min:
                        st.caption(f"💰 {format_salary(salary_min, salary_currency)}+")

                if i < len(postings):
                    st.markdown("---")
        else:
            st.info("No postings available")

    st.markdown("---")

    # Metadata
    with st.expander("ℹ️ Research Metadata"):
        st.write("**Original Request:**", brief.metadata.original_request)
        st.write("**Collection Time:**", brief.metadata.collection_timestamp)
        st.write("**Search Rounds:**", brief.metadata.search_rounds)
        st.write("**Raw Postings:**", brief.metadata.raw_posting_count)
        st.write("**Duplicates Removed:**", brief.metadata.duplicate_count)
        st.write("**Relevant Postings:**", brief.metadata.relevant_posting_count)
        st.write("**Analyzed Postings:**", brief.metadata.analyzed_posting_count)

        if brief.metadata.clarification_qa:
            st.markdown("**Clarifications Provided:**")
            for q, a in brief.metadata.clarification_qa.items():
                st.write(f"- **Q:** {q}")
                st.write(f"  **A:** {a}")

        if brief.metadata.assumptions:
            st.markdown("**Assumptions Made:**")
            for assumption in brief.metadata.assumptions:
                st.write(f"- {assumption}")

        if brief.metadata.warnings:
            st.markdown("**⚠️ Warnings:**")
            for warning in brief.metadata.warnings:
                st.warning(warning)


def render_export_buttons(brief: MarketBrief):
    """Render export buttons for downloading report.

    Args:
        brief: Market brief to export
    """
    st.markdown("### 📥 Export Report")

    col1, col2 = st.columns(2)

    with col1:
        # JSON export
        json_data = brief.model_dump_json(indent=2)
        st.download_button(
            label="Download JSON",
            data=json_data,
            file_name=f"workstreet_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True,
        )

    with col2:
        # Markdown export
        markdown_data = generate_markdown_report(brief)
        st.download_button(
            label="Download Markdown",
            data=markdown_data,
            file_name=f"workstreet_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
            mime="text/markdown",
            use_container_width=True,
        )

    with st.expander("Preview JSON report"):
        st.code(json_data, language="json")
    with st.expander("Preview Markdown report"):
        st.code(markdown_data, language="markdown")


def generate_markdown_report(brief: MarketBrief) -> str:
    """Generate markdown formatted report.

    Args:
        brief: Market brief data

    Returns:
        Markdown string
    """
    md = f"""# workstreet. Market Intelligence Report

**Generated:** {brief.metadata.collection_timestamp}
**Request:** {brief.metadata.original_request}

---

## Executive Summary

{brief.summary}

---

## Key Metrics

- **Job Postings Analyzed:** {brief.metadata.relevant_posting_count:,}
- **Data Confidence:** {brief.demand_insight.confidence.value}
- **Hiring Outlook:** {brief.hiring_outlook.value}

{brief.outlook_reason}

---

## Demand Insight

{brief.demand_insight.finding}

*Based on {brief.demand_insight.supporting_count} postings (Confidence: {brief.demand_insight.confidence.value})*

---

## Compensation Insight

{brief.compensation_insight.finding}

*Based on {brief.compensation_insight.supporting_count} postings (Confidence: {brief.compensation_insight.confidence.value})*

"""

    if brief.compensation_insight.limitations:
        md += f"\n⚠️ *{brief.compensation_insight.limitations}*\n"

    md += f"""
---

## Skills Insight

{brief.skills_insight.finding}

### Top 10 Skills

"""

    for i, skill in enumerate(brief.top_skills[:10], 1):
        md += f"{i}. **{skill.skill}** - mentioned in {skill.count} postings ({skill.percentage:.1f}%)\n"

    md += """
---

## Top Employers

"""

    for i, (employer, count) in enumerate(brief.top_employers[:10], 1):
        md += f"{i}. **{employer}** - {count} open positions\n"

    md += f"""
---

## Recommendations

**Suggested Job Title:** {brief.recommendations.suggested_title}

"""

    if brief.recommendations.salary_band:
        md += f"**Suggested Salary Band:** {brief.recommendations.salary_band}\n\n"

    if brief.recommendations.top_skills:
        md += "**Key Skills to Emphasize:**\n\n"
        md += ", ".join(brief.recommendations.top_skills)
        md += "\n"

    md += """
---

## Metadata

"""

    md += f"- **Search Rounds:** {brief.metadata.search_rounds}\n"
    md += f"- **Raw Postings Collected:** {brief.metadata.raw_posting_count}\n"
    md += f"- **Duplicates Removed:** {brief.metadata.duplicate_count}\n"
    md += f"- **Analyzed Postings:** {brief.metadata.analyzed_posting_count}\n"

    if brief.metadata.salary_coverage_percent is not None:
        md += f"- **Salary Disclosure Rate:** {brief.metadata.salary_coverage_percent:.0f}%\n"

    if brief.metadata.assumptions:
        md += "\n### Assumptions Made\n\n"
        for assumption in brief.metadata.assumptions:
            md += f"- {assumption}\n"

    md += "\n---\n\n*Generated by workstreet. - Evidence-backed talent market intelligence.*\n"

    return md


def execute_graph(request: str, currency: str):
    """Execute the graph with the given request.

    Args:
        request: User's hiring request
        currency: Preferred currency
    """
    try:
        # Initialize graph if needed
        if st.session_state.graph is None:
            with st.spinner("Initializing workstreet intelligence engine..."):
                st.session_state.graph = build_graph()

        # Create new thread and config
        thread_id = f"workstreet-{uuid4()}"
        st.session_state.thread_id = thread_id
        st.session_state.config = {"configurable": {"thread_id": thread_id}}

        # Initialize state
        initial_state = {
            "original_request": request,
            "currency": currency,
            "search_attempt": 0,
            "max_retries": config.MAX_SEARCH_RETRIES,
            "warnings": [],
            "api_errors": [],
            "assumptions": [],
            "collection_timestamp": datetime.now().isoformat(),
        }

        # Execute graph with progress tracking
        progress_container = st.container()

        with progress_container:
            st.info("🚀 Starting market research...")

            # Stream through graph execution
            for event in st.session_state.graph.stream(
                initial_state,
                st.session_state.config,
                stream_mode="values",
            ):
                # Update state
                st.session_state.state = event

            # Consume the stream until the actual interrupt is checkpointed.
            finish_run()
    except Exception as exc:
        record_failure(exc)


def resume_graph(answers: dict[str, str]):
    """Resume graph execution after clarification.

    Args:
        answers: User's answers to clarification questions
    """
    try:
        st.session_state.processing = True

        # Resume with Command
        progress_container = st.container()

        with progress_container:
            st.info("🔄 Resuming research with your answers...")

            # Stream through graph execution
            for event in st.session_state.graph.stream(
                Command(resume={"answers": answers}),
                st.session_state.config,
                stream_mode="values",
            ):
                # Update state
                st.session_state.state = event

            finish_run()
    except Exception as exc:
        record_failure(exc)


def record_failure(exc: Exception):
    """Persist a safe error across reruns without exposing credentials."""
    st.session_state.processing = False
    st.session_state.paused_for_clarification = False
    st.session_state.run_error = (
        f"Research stopped ({type(exc).__name__}). Check your Gemini model, access and quota "
        "and your Adzuna account, then start a new search."
    )


def finish_run():
    session = st.session_state
    session.processing = False
    snapshot = session.graph.get_state(session.config)
    session.state = snapshot.values
    session.paused_for_clarification = bool(snapshot.next and any(t.interrupts for t in snapshot.tasks))
    if session.paused_for_clarification:
        session.questions = snapshot.values["clarification_questions"]
        session.current_node = "clarify_request"
        return
    session.questions = []
    session.current_node = None
    if not snapshot.values.get("unique_postings"):
        session.run_error = "No listings returned. Try another role or check Adzuna and Gemini access."
        return
    session.market_brief = MarketBrief.model_validate(snapshot.values["market_brief"])


def main():
    """Main application entry point."""
    # Initialize session state
    initialize_session_state()

    # Render header
    render_header()

    # Check credentials
    if not check_credentials():
        st.stop()

    # Render request form
    request_text, currency, submitted = render_request_form()

    # Handle form submission
    if submitted and request_text:
        st.session_state.run_error = None
        st.session_state.state = None
        st.session_state.current_node = None
        st.session_state.processing = True
        st.session_state.paused_for_clarification = False
        st.session_state.questions = []
        st.session_state.market_brief = None
        st.rerun()

    # Execute graph if processing
    if st.session_state.processing and not st.session_state.paused_for_clarification:
        if request_text and currency:
            execute_graph(request_text, currency)
            st.rerun()

    if st.session_state.get("run_error"):
        st.error(st.session_state.run_error)

    # Handle clarification if needed
    if st.session_state.paused_for_clarification and st.session_state.questions:
        answers = render_clarification_form(st.session_state.questions)
        if answers:
            resume_graph(answers)
            st.rerun()

    # Display progress
    if st.session_state.state and not st.session_state.market_brief:
        render_progress(st.session_state.state)

    # Display dashboard if report is ready
    if st.session_state.market_brief:
        render_market_dashboard(st.session_state.market_brief, st.session_state.state or {})
        st.markdown("---")
        render_export_buttons(st.session_state.market_brief)

        # Show warnings if any
        if st.session_state.state and st.session_state.state.get("warnings"):
            with st.expander("⚠️ Warnings"):
                for warning in st.session_state.state["warnings"]:
                    st.warning(warning)

    # Sidebar info
    with st.sidebar:
        st.markdown("---")
        st.markdown("### About workstreet.")
        st.write(
            "Evidence-backed talent market intelligence powered by human-in-the-loop agentic workflows."
        )
        st.markdown("**Version:** 1.0.0")

        if st.session_state.thread_id:
            st.caption(f"Thread: {st.session_state.thread_id[:8]}...")


if __name__ == "__main__":
    main()
