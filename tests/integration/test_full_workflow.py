"""Integration tests for end-to-end workflow with mocked dependencies."""

import pytest
from src.graph import route_after_clarity, route_after_sufficiency
from src.services.salary_analysis import analyze_salaries
from src.services.deduplication import deduplicate_postings
from src.services.skills_analysis import aggregate_skills
from src.services.confidence import assess_confidence
from src.services.outlook import assess_outlook
from src.schemas import (
    BatchAnalysisResult,
    BatchSkillExtraction,
    NormalizedPosting,
    ConfidenceLevel,
    HiringOutlook,
)


class TestIntegratedWorkflowComponents:
    """Test integration of multiple service components together."""

    def test_full_analysis_pipeline_integration(self, sample_postings):
        """Verify complete analysis pipeline with real service functions."""
        # Arrange - Use sample postings from fixture
        postings = sample_postings

        # Act - Run through the analysis pipeline
        # 1. Deduplication
        unique_postings, dup_count = deduplicate_postings(postings)

        # 2. Salary analysis
        salary_stats = analyze_salaries(unique_postings)

        # 3. Mock skill extraction results
        batch_results = [
            BatchAnalysisResult(
                batch_id=1,
                postings_analyzed=len(unique_postings),
                skill_extractions=[
                    BatchSkillExtraction(
                        posting_id=p.posting_id,
                        skills=["Python", "Django", "Docker"]
                        if i % 2 == 0
                        else ["Python", "Flask"],
                    )
                    for i, p in enumerate(unique_postings)
                ],
            )
        ]

        # 4. Aggregate skills
        skill_frequencies = aggregate_skills(batch_results)

        # 5. Assess confidence
        confidence, conf_reason = assess_confidence(
            posting_count=len(unique_postings),
            salary_coverage=salary_stats["disclosure_percent"],
            search_attempts=1,
        )

        # 6. Assess outlook
        outlook, outlook_reason = assess_outlook(
            posting_count=len(unique_postings),
            skill_diversity=len(skill_frequencies),
            search_attempts=1,
        )

        # Assert - Verify pipeline produces valid results
        assert len(unique_postings) <= len(postings)
        assert dup_count >= 0
        assert salary_stats["count"] >= 0
        assert salary_stats["disclosure_percent"] >= 0
        assert len(skill_frequencies) > 0
        assert confidence in [
            ConfidenceLevel.HIGH,
            ConfidenceLevel.MEDIUM,
            ConfidenceLevel.LOW,
        ]
        assert outlook in [
            HiringOutlook.FAVOURABLE,
            HiringOutlook.COMPETITIVE,
            HiringOutlook.HARD_TO_FILL,
        ]
        assert isinstance(conf_reason, str)
        assert isinstance(outlook_reason, str)

    def test_routing_and_analysis_integration(self, clear_state, sample_postings):
        """Verify graph routing works with actual posting data."""
        # Arrange
        state = clear_state
        # Need 20+ postings for sufficiency (MIN_POSTINGS_THRESHOLD)
        from src.config import config

        enough_postings = []
        for i in range(config.MIN_POSTINGS_THRESHOLD):
            posting = NormalizedPosting(
                posting_id=f"post_{i}",
                title="Python Developer",
                employer=f"Company {i}",
                location="SF",
                country="US",
                description="Test",
            )
            enough_postings.append(posting)

        state["unique_postings"] = [p.model_dump() for p in enough_postings]

        # Act - Test routing decisions
        clarity_route = route_after_clarity(state)
        sufficiency_route = route_after_sufficiency(state)

        # Assert
        assert clarity_route == "plan_search"  # Clear state routes to planning
        assert sufficiency_route == "analyze_market"  # 20+ postings is sufficient

    def test_end_to_end_data_flow(self):
        """Verify data flows correctly through complete pipeline."""
        # Arrange - Create test data with unique employers to avoid fingerprint duplication
        raw_postings = [
            NormalizedPosting(
                posting_id=f"job_{i}",
                title="Python Developer" if i < 15 else "Data Engineer",
                employer=f"Company_{i}",  # Unique employer for each posting
                location="San Francisco, CA",
                country="US",
                description=f"Role {i}",
                salary_min=100000.0 + (i * 5000),
                salary_max=140000.0 + (i * 5000),
                salary_currency="USD",
                salary_period="annual",
            )
            for i in range(30)
        ]

        # Act - Process through pipeline
        # Step 1: Deduplicate
        unique, dup_count = deduplicate_postings(raw_postings)

        # Step 2: Analyze salaries
        salary_stats = analyze_salaries(unique)

        # Step 3: Mock batch skill extraction
        batch_results = [
            BatchAnalysisResult(
                batch_id=1,
                postings_analyzed=len(unique),
                skill_extractions=[
                    BatchSkillExtraction(
                        posting_id=p.posting_id,
                        skills=["Python", "Django", "PostgreSQL", "Docker", "AWS"]
                        if "Python" in p.title
                        else ["Python", "Spark", "Airflow", "SQL"],
                    )
                    for p in unique
                ],
            )
        ]

        # Step 4: Aggregate skills
        skills = aggregate_skills(batch_results)

        # Step 5: Confidence and outlook
        confidence, _ = assess_confidence(
            len(unique), salary_stats["disclosure_percent"], 1
        )
        outlook, _ = assess_outlook(len(unique), len(skills), 1)

        # Assert - Verify complete flow produces valid insights
        assert len(unique) == 30  # No duplicates with unique employers
        assert dup_count == 0
        assert salary_stats["median"] is not None
        assert salary_stats["count"] == 30
        assert len(skills) > 0
        assert skills[0].skill in [
            "Python",
            "Django",
            "PostgreSQL",
            "Docker",
            "AWS",
            "Spark",
            "Airflow",
            "SQL",
        ]
        assert confidence == ConfidenceLevel.MEDIUM  # 30 postings = medium
        assert outlook in [HiringOutlook.COMPETITIVE, HiringOutlook.FAVOURABLE]

    def test_insufficient_data_handling(self):
        """Verify system handles insufficient data gracefully."""
        # Arrange - Very limited data
        few_postings = [
            NormalizedPosting(
                posting_id="job_1",
                title="Rare Specialist",
                employer="Company A",
                location="Remote",
                country="US",
                description="Niche role",
            )
        ]

        # Act
        unique, _ = deduplicate_postings(few_postings)
        salary_stats = analyze_salaries(unique)

        batch_results = [
            BatchAnalysisResult(
                batch_id=1,
                postings_analyzed=1,
                skill_extractions=[
                    BatchSkillExtraction(posting_id="job_1", skills=["Python"])
                ],
            )
        ]
        skills = aggregate_skills(batch_results)

        confidence, conf_reason = assess_confidence(len(unique), 0.0, 3)
        outlook, outlook_reason = assess_outlook(len(unique), len(skills), 3)

        # Assert - System handles gracefully
        assert len(unique) == 1
        assert salary_stats["median"] is None
        assert len(skills) == 1
        assert confidence == ConfidenceLevel.LOW
        assert outlook == HiringOutlook.FAVOURABLE
        assert "only 1 posting" in conf_reason.lower()
