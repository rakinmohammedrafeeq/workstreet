"""Unit tests for skill extraction and normalization."""

import pytest
from unittest.mock import Mock, patch

from src.schemas import (
    BatchAnalysisResult,
    BatchSkillExtraction,
    NormalizedPosting,
    SkillFrequency,
)
from src.services.skills_analysis import (
    aggregate_skills,
    extract_skills_batch,
    normalize_skill,
)


class TestAliasNormalization:
    """Tests for skill alias normalization."""

    def test_js_normalized_to_javascript(self):
        """Verify JS -> JavaScript normalization."""
        assert normalize_skill("js") == "JavaScript"
        assert normalize_skill("JS") == "JavaScript"
        assert normalize_skill("Js") == "JavaScript"

    def test_k8s_normalized_to_kubernetes(self):
        """Verify k8s -> Kubernetes normalization."""
        assert normalize_skill("k8s") == "Kubernetes"
        assert normalize_skill("K8s") == "Kubernetes"
        assert normalize_skill("K8S") == "Kubernetes"

    def test_postgres_normalized_to_postgresql(self):
        """Verify postgres -> PostgreSQL normalization."""
        assert normalize_skill("postgres") == "PostgreSQL"
        assert normalize_skill("Postgres") == "PostgreSQL"
        assert normalize_skill("POSTGRES") == "PostgreSQL"

    def test_react_js_normalized(self):
        """Verify react.js -> React normalization."""
        assert normalize_skill("react.js") == "React"
        assert normalize_skill("React.js") == "React"

    def test_node_js_normalized(self):
        """Verify node.js -> Node.js normalization."""
        assert normalize_skill("node.js") == "Node.js"
        assert normalize_skill("Node.js") == "Node.js"

    def test_ts_normalized_to_typescript(self):
        """Verify ts -> TypeScript normalization."""
        assert normalize_skill("ts") == "TypeScript"
        assert normalize_skill("TS") == "TypeScript"

    def test_common_acronyms_uppercase(self):
        """Verify common acronyms are uppercased."""
        assert normalize_skill("api") == "API"
        assert normalize_skill("aws") == "AWS"
        assert normalize_skill("sql") == "SQL"
        assert normalize_skill("rest") == "REST"
        assert normalize_skill("html") == "HTML"
        assert normalize_skill("css") == "CSS"
        assert normalize_skill("ml") == "ML"
        assert normalize_skill("ai") == "AI"

    def test_title_case_for_other_skills(self):
        """Verify non-alias, non-acronym skills are title-cased."""
        assert normalize_skill("python") == "Python"
        assert normalize_skill("django") == "Django"
        assert normalize_skill("docker") == "Docker"
        assert normalize_skill("terraform") == "Terraform"

    def test_empty_string_returns_empty(self):
        """Verify empty string returns empty."""
        assert normalize_skill("") == ""
        assert normalize_skill("   ") == ""

    def test_whitespace_trimmed(self):
        """Verify leading/trailing whitespace is trimmed."""
        assert normalize_skill("  python  ") == "Python"
        assert normalize_skill("\tjavascript\n") == "Javascript"


class TestOncePerPostingCounting:
    """Tests for counting each skill once per posting."""

    def test_aggregate_counts_skill_once_per_posting(self):
        """Verify same skill mentioned twice in one posting counts only once."""
        # Arrange
        batch_results = [
            BatchAnalysisResult(
                batch_id=1,
                postings_analyzed=1,
                skill_extractions=[
                    BatchSkillExtraction(
                        posting_id="post_1",
                        skills=["Python", "Python", "Django"],  # Python duplicated
                    )
                ],
            )
        ]

        # Act
        skill_frequencies = aggregate_skills(batch_results)

        # Assert
        python_freq = next(sf for sf in skill_frequencies if sf.skill == "Python")
        assert python_freq.count == 1  # Should count only once
        assert len(python_freq.supporting_posting_ids) == 1

    def test_aggregate_different_postings_counted_separately(self):
        """Verify same skill in different postings is counted separately."""
        # Arrange
        batch_results = [
            BatchAnalysisResult(
                batch_id=1,
                postings_analyzed=2,
                skill_extractions=[
                    BatchSkillExtraction(posting_id="post_1", skills=["Python"]),
                    BatchSkillExtraction(posting_id="post_2", skills=["Python"]),
                ],
            )
        ]

        # Act
        skill_frequencies = aggregate_skills(batch_results)

        # Assert
        python_freq = next(sf for sf in skill_frequencies if sf.skill == "Python")
        assert python_freq.count == 2
        assert len(python_freq.supporting_posting_ids) == 2


class TestBatchAggregation:
    """Tests for merging skills across multiple batches."""

    def test_aggregate_across_batches_without_double_counting(self):
        """Verify merging across batches doesn't double-count same posting."""
        # Arrange
        batch_results = [
            BatchAnalysisResult(
                batch_id=1,
                postings_analyzed=2,
                skill_extractions=[
                    BatchSkillExtraction(
                        posting_id="post_1", skills=["Python", "Django"]
                    ),
                    BatchSkillExtraction(
                        posting_id="post_2", skills=["Python", "Flask"]
                    ),
                ],
            ),
            BatchAnalysisResult(
                batch_id=2,
                postings_analyzed=1,
                skill_extractions=[
                    BatchSkillExtraction(
                        posting_id="post_3", skills=["Python", "FastAPI"]
                    ),
                ],
            ),
        ]

        # Act
        skill_frequencies = aggregate_skills(batch_results)

        # Assert
        python_freq = next(sf for sf in skill_frequencies if sf.skill == "Python")
        assert python_freq.count == 3  # 3 different postings
        assert len(python_freq.supporting_posting_ids) == 3
        assert set(python_freq.supporting_posting_ids) == {"post_1", "post_2", "post_3"}

    def test_aggregate_handles_same_posting_across_batches(self):
        """Verify same posting_id across batches is counted only once."""
        # Arrange
        # This shouldn't happen in practice, but test defensive behavior
        batch_results = [
            BatchAnalysisResult(
                batch_id=1,
                postings_analyzed=1,
                skill_extractions=[
                    BatchSkillExtraction(posting_id="post_1", skills=["Python"]),
                ],
            ),
            BatchAnalysisResult(
                batch_id=2,
                postings_analyzed=1,
                skill_extractions=[
                    BatchSkillExtraction(
                        posting_id="post_1", skills=["Python"]
                    ),  # Same posting
                ],
            ),
        ]

        # Act
        skill_frequencies = aggregate_skills(batch_results)

        # Assert
        python_freq = next(sf for sf in skill_frequencies if sf.skill == "Python")
        assert python_freq.count == 1  # Should deduplicate by posting_id
        assert len(python_freq.supporting_posting_ids) == 1


class TestSkillFrequencyCalculation:
    """Tests for skill frequency and percentage calculation."""

    def test_frequency_percentage_calculation(self):
        """Verify (count / total_postings) * 100 is correct."""
        # Arrange
        batch_results = [
            BatchAnalysisResult(
                batch_id=1,
                postings_analyzed=10,
                skill_extractions=[
                    BatchSkillExtraction(
                        posting_id=f"post_{i}", skills=["Python"] if i < 7 else []
                    )
                    for i in range(10)
                ],
            )
        ]

        # Act
        skill_frequencies = aggregate_skills(batch_results)

        # Assert
        python_freq = next(sf for sf in skill_frequencies if sf.skill == "Python")
        assert python_freq.count == 7
        assert python_freq.percentage == 70.0  # 7 out of 10 = 70%

    def test_sorted_by_frequency_descending(self):
        """Verify results are sorted by count descending."""
        # Arrange
        batch_results = [
            BatchAnalysisResult(
                batch_id=1,
                postings_analyzed=5,
                skill_extractions=[
                    BatchSkillExtraction(
                        posting_id="post_1", skills=["Python", "Django"]
                    ),
                    BatchSkillExtraction(
                        posting_id="post_2", skills=["Python", "Flask"]
                    ),
                    BatchSkillExtraction(
                        posting_id="post_3", skills=["Python", "FastAPI"]
                    ),
                    BatchSkillExtraction(posting_id="post_4", skills=["Django"]),
                    BatchSkillExtraction(posting_id="post_5", skills=["React"]),
                ],
            )
        ]

        # Act
        skill_frequencies = aggregate_skills(batch_results)

        # Assert
        # Python: 3, Django: 2, Flask: 1, FastAPI: 1, React: 1
        assert skill_frequencies[0].skill == "Python"
        assert skill_frequencies[0].count == 3
        assert skill_frequencies[1].skill == "Django"
        assert skill_frequencies[1].count == 2

    def test_empty_batches_returns_empty_list(self):
        """Verify empty batch results returns empty skill list."""
        # Arrange
        batch_results = []

        # Act
        skill_frequencies = aggregate_skills(batch_results)

        # Assert
        assert skill_frequencies == []

    def test_zero_postings_analyzed_returns_empty(self):
        """Verify zero total postings returns empty list."""
        # Arrange
        batch_results = [
            BatchAnalysisResult(
                batch_id=1,
                postings_analyzed=0,
                skill_extractions=[],
            )
        ]

        # Act
        skill_frequencies = aggregate_skills(batch_results)

        # Assert
        assert skill_frequencies == []


class TestSkillExtraction:
    """Tests for LLM-based skill extraction (mocked)."""

    @patch("src.services.skills_analysis.ChatGoogleGenerativeAI")
    def test_extract_skills_batch_with_mock_llm(self, mock_llm_class):
        """Verify skill extraction with mocked LLM responses."""
        # Arrange
        mock_llm = Mock()
        mock_response = Mock()
        mock_response.content = "Python\nDjango\nDocker\nPostgreSQL"
        mock_llm.invoke.return_value = mock_response
        mock_llm_class.return_value = mock_llm

        postings = [
            NormalizedPosting(
                posting_id="1",
                title="Python Developer",
                employer="Tech Corp",
                location="SF",
                country="US",
                description="Python developer with Django experience.",
            )
        ]

        # Act
        result = extract_skills_batch(postings, batch_id=1)

        # Assert
        assert result.batch_id == 1
        assert result.postings_analyzed == 1
        assert len(result.skill_extractions) == 1
        assert result.skill_extractions[0].posting_id == "1"
        assert "Python" in result.skill_extractions[0].skills
        assert "Django" in result.skill_extractions[0].skills

    def test_extract_skills_empty_batch(self):
        """Verify empty batch returns empty result."""
        # Arrange
        postings = []

        # Act
        result = extract_skills_batch(postings, batch_id=1)

        # Assert
        assert result.batch_id == 1
        assert result.postings_analyzed == 0
        assert len(result.skill_extractions) == 0
        assert result.notes == "Empty batch"

    @patch("src.services.skills_analysis.ChatGoogleGenerativeAI")
    def test_extract_skills_handles_llm_error(self, mock_llm_class):
        """Verify graceful handling of LLM errors."""
        # Arrange
        mock_llm = Mock()
        mock_llm.invoke.side_effect = Exception("API Error")
        mock_llm_class.return_value = mock_llm

        postings = [
            NormalizedPosting(
                posting_id="1",
                title="Developer",
                employer="Corp",
                location="SF",
                country="US",
                description="Test",
            )
        ]

        # Act
        result = extract_skills_batch(postings, batch_id=1)

        # Assert
        assert result.postings_analyzed == 1
        assert len(result.skill_extractions) == 1
        assert result.skill_extractions[0].skills == []  # Empty on error

    @patch("src.services.skills_analysis.ChatGoogleGenerativeAI")
    def test_extract_skills_parses_comma_separated(self, mock_llm_class):
        """Verify comma-separated skill responses are parsed correctly."""
        # Arrange
        mock_llm = Mock()
        mock_response = Mock()
        mock_response.content = "Python, Django, Docker, PostgreSQL"
        mock_llm.invoke.return_value = mock_response
        mock_llm_class.return_value = mock_llm

        postings = [
            NormalizedPosting(
                posting_id="1",
                title="Developer",
                employer="Corp",
                location="SF",
                country="US",
                description="Test",
            )
        ]

        # Act
        result = extract_skills_batch(postings, batch_id=1)

        # Assert
        skills = result.skill_extractions[0].skills
        assert "Python" in skills
        assert "Django" in skills
        assert "Docker" in skills
