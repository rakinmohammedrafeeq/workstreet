"""Report export services for JSON and Markdown formats."""

from pathlib import Path

from ..schemas import MarketBrief


def export_json(brief: MarketBrief, output_path: Path) -> None:
    """Export market brief as JSON.

    Args:
        brief: Validated MarketBrief instance
        output_path: Path to output JSON file
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    json_content = brief.model_dump_json(indent=2)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(json_content)


def export_markdown(brief: MarketBrief, output_path: Path) -> None:
    """Export market brief as formatted Markdown report.

    Args:
        brief: Validated MarketBrief instance
        output_path: Path to output Markdown file
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Build markdown content
    lines = []

    # Header
    lines.append("# workstreet. Market Intelligence Report")
    lines.append("")
    lines.append(f"**Role:** {brief.metadata.original_request}")
    lines.append(f"**Collection Date:** {brief.metadata.collection_timestamp}")
    lines.append(
        f"**Confidence:** {brief.demand_insight.confidence.value} | **Outlook:** {brief.hiring_outlook.value}"
    )
    lines.append("")
    lines.append("---")
    lines.append("")

    # Summary
    lines.append("## Executive Summary")
    lines.append("")
    lines.append(brief.summary)
    lines.append("")

    # Hiring Outlook
    lines.append("## Hiring Outlook")
    lines.append("")
    lines.append(f"**{brief.hiring_outlook.value}**")
    lines.append("")
    lines.append(brief.outlook_reason)
    lines.append("")

    # Key Insights
    lines.append("## Key Insights")
    lines.append("")

    # Demand
    lines.append("### Market Demand")
    lines.append("")
    lines.append(f"**Finding:** {brief.demand_insight.finding}")
    lines.append("")
    lines.append(
        f"- **Confidence:** {brief.demand_insight.confidence.value} ({brief.demand_insight.supporting_count} postings)"
    )
    if brief.demand_insight.limitations:
        lines.append(f"- **Limitations:** {brief.demand_insight.limitations}")
    lines.append("")

    # Compensation
    lines.append("### Compensation Analysis")
    lines.append("")
    lines.append(f"**Finding:** {brief.compensation_insight.finding}")
    lines.append("")
    lines.append(
        f"- **Confidence:** {brief.compensation_insight.confidence.value} ({brief.compensation_insight.supporting_count} postings with salary data)"
    )
    if brief.compensation_insight.limitations:
        lines.append(f"- **Limitations:** {brief.compensation_insight.limitations}")
    lines.append("")

    # Skills
    lines.append("### Required Skills")
    lines.append("")
    lines.append(f"**Finding:** {brief.skills_insight.finding}")
    lines.append("")
    lines.append(
        f"- **Confidence:** {brief.skills_insight.confidence.value} (based on {brief.skills_insight.supporting_count} postings)"
    )
    if brief.skills_insight.limitations:
        lines.append(f"- **Limitations:** {brief.skills_insight.limitations}")
    lines.append("")

    # Recommendations
    lines.append("## Hiring Recommendations")
    lines.append("")
    lines.append(f"**Suggested Job Title:** {brief.recommendations.suggested_title}")
    lines.append("")

    if brief.recommendations.salary_band:
        lines.append(f"**Salary Band:** {brief.recommendations.salary_band}")
        lines.append("")

    if brief.recommendations.top_skills:
        lines.append("**Key Skills to Emphasize:**")
        lines.append("")
        for skill in brief.recommendations.top_skills:
            lines.append(f"- {skill}")
        lines.append("")

    # Evidence: Top Employers
    if brief.top_employers:
        lines.append("## Evidence: Top Hiring Employers")
        lines.append("")
        lines.append("| Employer | Postings |")
        lines.append("|----------|----------|")
        for employer, count in brief.top_employers[:10]:
            lines.append(f"| {employer} | {count} |")
        lines.append("")

    # Evidence: Top Skills
    if brief.top_skills:
        lines.append("## Evidence: Most Requested Skills")
        lines.append("")
        lines.append("| Skill | Frequency | Percentage |")
        lines.append("|-------|-----------|------------|")
        for skill in brief.top_skills[:15]:
            lines.append(f"| {skill.skill} | {skill.count} | {skill.percentage}% |")
        lines.append("")

    # Metadata
    lines.append("## Research Metadata")
    lines.append("")
    lines.append(f"- **Search Rounds:** {brief.metadata.search_rounds}")
    lines.append(f"- **Raw Postings:** {brief.metadata.raw_posting_count}")
    lines.append(f"- **Duplicates Removed:** {brief.metadata.duplicate_count}")
    lines.append(f"- **Relevant Postings:** {brief.metadata.relevant_posting_count}")
    lines.append(f"- **Analyzed Postings:** {brief.metadata.analyzed_posting_count}")

    if brief.metadata.salary_coverage_percent is not None:
        lines.append(
            f"- **Salary Disclosure Rate:** {brief.metadata.salary_coverage_percent:.1f}%"
        )

    if brief.metadata.assumptions:
        lines.append("")
        lines.append("**Assumptions Made:**")
        for assumption in brief.metadata.assumptions:
            lines.append(f"- {assumption}")

    if brief.metadata.warnings:
        lines.append("")
        lines.append("**Warnings:**")
        for warning in brief.metadata.warnings:
            lines.append(f"- {warning}")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(
        "*Generated by workstreet. — Evidence-backed talent market intelligence*"
    )
    lines.append("")

    # Write to file
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
