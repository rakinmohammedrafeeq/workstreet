"""Unit tests for confidence level assessment."""

import pytest

from src.schemas import ConfidenceLevel
from src.services.confidence import assess_confidence


class TestHighConfidence:
    """Tests for high confidence criteria."""

    def test_high_confidence_criteria(self):
        """Verify high confidence: 50+ postings AND 30%+ salary coverage."""
        # Arrange
        posting_count = 50
        salary_coverage = 0.35  # 35%
        search_attempts = 1

        # Act
        level, reason = assess_confidence(
            posting_count, salary_coverage, search_attempts
        )

        # Assert
        assert level == ConfidenceLevel.HIGH
        assert "High confidence" in reason
        assert "50 postings" in reason

    def test_high_confidence_with_percentage_input(self):
        """Verify high confidence with salary_coverage as percentage (0-100)."""
        # Arrange
        posting_count = 60
        salary_coverage = 40.0  # 40% (should be normalized to 0.40)
        search_attempts = 1

        # Act
        level, reason = assess_confidence(
            posting_count, salary_coverage, search_attempts
        )

        # Assert
        assert level == ConfidenceLevel.HIGH
        assert "High confidence" in reason

    def test_high_confidence_exactly_at_thresholds(self):
        """Verify exactly at thresholds: 50 postings and 30% coverage."""
        # Arrange
        posting_count = 50
        salary_coverage = 0.30
        search_attempts = 1

        # Act
        level, reason = assess_confidence(
            posting_count, salary_coverage, search_attempts
        )

        # Assert
        assert level == ConfidenceLevel.HIGH

    def test_not_high_with_low_coverage(self):
        """Verify NOT high confidence if coverage below 30% despite many postings."""
        # Arrange
        posting_count = 100  # Many postings
        salary_coverage = 0.25  # But low coverage
        search_attempts = 1

        # Act
        level, reason = assess_confidence(
            posting_count, salary_coverage, search_attempts
        )

        # Assert
        assert level != ConfidenceLevel.HIGH
        assert level == ConfidenceLevel.MEDIUM  # Falls to medium (20+ postings)


class TestMediumConfidence:
    """Tests for medium confidence criteria."""

    def test_medium_confidence_many_postings(self):
        """Verify medium confidence: 20+ postings."""
        # Arrange
        posting_count = 25
        salary_coverage = 0.15  # Low coverage but enough postings
        search_attempts = 1

        # Act
        level, reason = assess_confidence(
            posting_count, salary_coverage, search_attempts
        )

        # Assert
        assert level == ConfidenceLevel.MEDIUM
        assert "Medium confidence" in reason
        assert "25 postings" in reason

    def test_medium_confidence_good_coverage(self):
        """Verify medium confidence: 10+ postings AND 50%+ salary coverage."""
        # Arrange
        posting_count = 15
        salary_coverage = 0.55
        search_attempts = 1

        # Act
        level, reason = assess_confidence(
            posting_count, salary_coverage, search_attempts
        )

        # Assert
        assert level == ConfidenceLevel.MEDIUM
        assert "Medium confidence" in reason
        assert "strong salary coverage" in reason

    def test_medium_confidence_exactly_at_threshold(self):
        """Verify medium confidence at exactly 20 postings."""
        # Arrange
        posting_count = 20
        salary_coverage = 0.10
        search_attempts = 1

        # Act
        level, reason = assess_confidence(
            posting_count, salary_coverage, search_attempts
        )

        # Assert
        assert level == ConfidenceLevel.MEDIUM

    def test_medium_confidence_min_with_coverage(self):
        """Verify medium confidence at exactly 10 postings with 50% coverage."""
        # Arrange
        posting_count = 10
        salary_coverage = 0.50
        search_attempts = 1

        # Act
        level, reason = assess_confidence(
            posting_count, salary_coverage, search_attempts
        )

        # Assert
        assert level == ConfidenceLevel.MEDIUM


class TestLowConfidence:
    """Tests for low confidence criteria."""

    def test_low_confidence_few_postings(self):
        """Verify low confidence: <10 postings."""
        # Arrange
        posting_count = 5
        salary_coverage = 0.80  # Even with high coverage
        search_attempts = 1

        # Act
        level, reason = assess_confidence(
            posting_count, salary_coverage, search_attempts
        )

        # Assert
        assert level == ConfidenceLevel.LOW
        assert "Low confidence" in reason
        assert "only 5 postings" in reason

    def test_low_confidence_limited_coverage(self):
        """Verify low confidence: 10-19 postings with low coverage."""
        # Arrange
        posting_count = 15
        salary_coverage = 0.20  # Below 50%
        search_attempts = 1

        # Act
        level, reason = assess_confidence(
            posting_count, salary_coverage, search_attempts
        )

        # Assert
        assert level == ConfidenceLevel.LOW
        assert "Low confidence" in reason
        assert "limited salary data" in reason

    def test_low_confidence_mentions_retries(self):
        """Verify low confidence reason includes search attempts when >1."""
        # Arrange
        posting_count = 8
        salary_coverage = 0.30
        search_attempts = 3

        # Act
        level, reason = assess_confidence(
            posting_count, salary_coverage, search_attempts
        )

        # Assert
        assert level == ConfidenceLevel.LOW
        assert "after 3 search attempts" in reason

    def test_low_confidence_zero_postings(self):
        """Verify low confidence with zero postings."""
        # Arrange
        posting_count = 0
        salary_coverage = 0.0
        search_attempts = 2

        # Act
        level, reason = assess_confidence(
            posting_count, salary_coverage, search_attempts
        )

        # Assert
        assert level == ConfidenceLevel.LOW
        assert "only 0 postings" in reason


class TestReturnType:
    """Tests for correct return type."""

    def test_returns_tuple(self):
        """Verify function returns tuple of (ConfidenceLevel, str)."""
        # Arrange
        posting_count = 30
        salary_coverage = 0.40
        search_attempts = 1

        # Act
        result = assess_confidence(posting_count, salary_coverage, search_attempts)

        # Assert
        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], ConfidenceLevel)
        assert isinstance(result[1], str)

    def test_confidence_level_enum_type(self):
        """Verify returned ConfidenceLevel is valid enum value."""
        # Arrange
        posting_count = 25
        salary_coverage = 0.30
        search_attempts = 1

        # Act
        level, _ = assess_confidence(posting_count, salary_coverage, search_attempts)

        # Assert
        assert level in [
            ConfidenceLevel.HIGH,
            ConfidenceLevel.MEDIUM,
            ConfidenceLevel.LOW,
        ]
