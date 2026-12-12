"""Unit tests for hiring outlook assessment."""

import pytest

from src.schemas import HiringOutlook
from src.services.outlook import assess_outlook


class TestHardToFill:
    """Tests for 'Hard to Fill' outlook criteria."""

    def test_hard_to_fill_criteria(self):
        """Verify hard to fill: 60+ postings AND 15+ unique skills."""
        # Arrange
        posting_count = 65
        skill_diversity = 18
        search_attempts = 1

        # Act
        outlook, reason = assess_outlook(
            posting_count, skill_diversity, search_attempts
        )

        # Assert
        assert outlook == HiringOutlook.HARD_TO_FILL
        assert "High demand" in reason
        assert "diverse skill requirements" in reason

    def test_hard_to_fill_exactly_at_thresholds(self):
        """Verify exactly at thresholds: 60 postings and 15 skills."""
        # Arrange
        posting_count = 60
        skill_diversity = 15
        search_attempts = 1

        # Act
        outlook, reason = assess_outlook(
            posting_count, skill_diversity, search_attempts
        )

        # Assert
        assert outlook == HiringOutlook.HARD_TO_FILL

    def test_not_hard_to_fill_with_low_skills(self):
        """Verify NOT hard to fill if skills below 15 despite many postings."""
        # Arrange
        posting_count = 100
        skill_diversity = 10  # Below threshold
        search_attempts = 1

        # Act
        outlook, reason = assess_outlook(
            posting_count, skill_diversity, search_attempts
        )

        # Assert
        assert outlook != HiringOutlook.HARD_TO_FILL
        assert outlook == HiringOutlook.COMPETITIVE

    def test_not_hard_to_fill_with_few_postings(self):
        """Verify NOT hard to fill if postings below 60 despite high skill diversity."""
        # Arrange
        posting_count = 50
        skill_diversity = 20  # Above threshold
        search_attempts = 1

        # Act
        outlook, reason = assess_outlook(
            posting_count, skill_diversity, search_attempts
        )

        # Assert
        assert outlook != HiringOutlook.HARD_TO_FILL
        assert outlook == HiringOutlook.COMPETITIVE


class TestCompetitive:
    """Tests for 'Competitive' outlook criteria."""

    def test_competitive_many_postings(self):
        """Verify competitive: 25+ postings."""
        # Arrange
        posting_count = 30
        skill_diversity = 5
        search_attempts = 1

        # Act
        outlook, reason = assess_outlook(
            posting_count, skill_diversity, search_attempts
        )

        # Assert
        assert outlook == HiringOutlook.COMPETITIVE
        assert "Competitive market" in reason
        assert "30 active postings" in reason

    def test_competitive_diverse_skills(self):
        """Verify competitive: 10+ unique skills."""
        # Arrange
        posting_count = 15
        skill_diversity = 12
        search_attempts = 1

        # Act
        outlook, reason = assess_outlook(
            posting_count, skill_diversity, search_attempts
        )

        # Assert
        assert outlook == HiringOutlook.COMPETITIVE
        assert "diverse skills" in reason
        assert "12 skills" in reason

    def test_competitive_exactly_at_posting_threshold(self):
        """Verify competitive at exactly 25 postings."""
        # Arrange
        posting_count = 25
        skill_diversity = 5
        search_attempts = 1

        # Act
        outlook, reason = assess_outlook(
            posting_count, skill_diversity, search_attempts
        )

        # Assert
        assert outlook == HiringOutlook.COMPETITIVE

    def test_competitive_exactly_at_skill_threshold(self):
        """Verify competitive at exactly 10 unique skills."""
        # Arrange
        posting_count = 15
        skill_diversity = 10
        search_attempts = 1

        # Act
        outlook, reason = assess_outlook(
            posting_count, skill_diversity, search_attempts
        )

        # Assert
        assert outlook == HiringOutlook.COMPETITIVE


class TestFavourable:
    """Tests for 'Favourable' outlook criteria."""

    def test_favourable_low_postings(self):
        """Verify favourable: <10 postings (limited competition)."""
        # Arrange
        posting_count = 5
        skill_diversity = 3
        search_attempts = 1

        # Act
        outlook, reason = assess_outlook(
            posting_count, skill_diversity, search_attempts
        )

        # Assert
        assert outlook == HiringOutlook.FAVOURABLE
        assert "Favourable market" in reason
        assert "limited competition" in reason
        assert "5 postings" in reason

    def test_favourable_moderate_demand(self):
        """Verify favourable: 10-24 postings with <10 skills (moderate demand)."""
        # Arrange
        posting_count = 15
        skill_diversity = 7
        search_attempts = 1

        # Act
        outlook, reason = assess_outlook(
            posting_count, skill_diversity, search_attempts
        )

        # Assert
        assert outlook == HiringOutlook.FAVOURABLE
        assert "Favourable market" in reason
        assert "moderate demand" in reason

    def test_favourable_zero_postings(self):
        """Verify favourable with zero postings."""
        # Arrange
        posting_count = 0
        skill_diversity = 0
        search_attempts = 2

        # Act
        outlook, reason = assess_outlook(
            posting_count, skill_diversity, search_attempts
        )

        # Assert
        assert outlook == HiringOutlook.FAVOURABLE
        assert "limited competition" in reason


class TestReturnType:
    """Tests for correct return type."""

    def test_returns_tuple(self):
        """Verify function returns tuple of (HiringOutlook, str)."""
        # Arrange
        posting_count = 30
        skill_diversity = 8
        search_attempts = 1

        # Act
        result = assess_outlook(posting_count, skill_diversity, search_attempts)

        # Assert
        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], HiringOutlook)
        assert isinstance(result[1], str)

    def test_hiring_outlook_enum_type(self):
        """Verify returned HiringOutlook is valid enum value."""
        # Arrange
        posting_count = 25
        skill_diversity = 12
        search_attempts = 1

        # Act
        outlook, _ = assess_outlook(posting_count, skill_diversity, search_attempts)

        # Assert
        assert outlook in [
            HiringOutlook.FAVOURABLE,
            HiringOutlook.COMPETITIVE,
            HiringOutlook.HARD_TO_FILL,
        ]


class TestEdgeCases:
    """Tests for edge cases and boundary conditions."""

    def test_very_high_values(self):
        """Verify correct classification with very high values."""
        # Arrange
        posting_count = 500
        skill_diversity = 50
        search_attempts = 1

        # Act
        outlook, reason = assess_outlook(
            posting_count, skill_diversity, search_attempts
        )

        # Assert
        assert outlook == HiringOutlook.HARD_TO_FILL

    def test_search_attempts_parameter_not_used(self):
        """Verify search_attempts parameter doesn't affect classification."""
        # Arrange
        posting_count = 30
        skill_diversity = 8

        # Act
        outlook1, _ = assess_outlook(posting_count, skill_diversity, 1)
        outlook2, _ = assess_outlook(posting_count, skill_diversity, 5)

        # Assert
        assert outlook1 == outlook2
