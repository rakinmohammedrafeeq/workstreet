"""Unit tests for job posting deduplication logic."""

import pytest

from src.schemas import NormalizedPosting
from src.services.deduplication import deduplicate_postings


class TestIdBasedDeduplication:
    """Tests for deduplication using posting_id."""

    def test_id_based_deduplication(self):
        """Verify postings with duplicate posting_id are removed."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="12345",
                title="Python Developer",
                employer="Tech Corp",
                location="San Francisco, CA",
                country="US",
                description="First occurrence",
            ),
            NormalizedPosting(
                posting_id="12345",  # Duplicate ID
                title="Python Developer",
                employer="Tech Corp",
                location="San Francisco, CA",
                country="US",
                description="Second occurrence - should be removed",
            ),
            NormalizedPosting(
                posting_id="67890",
                title="Data Engineer",
                employer="DataCo",
                location="New York, NY",
                country="US",
                description="Unique posting",
            ),
        ]

        # Act
        unique, duplicate_count = deduplicate_postings(postings)

        # Assert
        assert len(unique) == 2
        assert duplicate_count == 1
        assert unique[0].posting_id == "12345"
        assert unique[1].posting_id == "67890"

    def test_preserves_first_occurrence(self):
        """Verify that first occurrence is kept when duplicates exist."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="AAA",
                title="First",
                employer="Corp",
                location="NYC",
                country="US",
                description="First description",
            ),
            NormalizedPosting(
                posting_id="AAA",
                title="Second",
                employer="Corp",
                location="NYC",
                country="US",
                description="Second description",
            ),
        ]

        # Act
        unique, _ = deduplicate_postings(postings)

        # Assert
        assert len(unique) == 1
        assert unique[0].description == "First description"


class TestFingerprintDeduplication:
    """Tests for deduplication using composite fingerprint (title, employer, location)."""

    def test_fingerprint_deduplication(self):
        """Verify postings with same (title, employer, location) are removed."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="111",
                title="Python Developer",
                employer="Tech Corp",
                location="San Francisco, CA",
                country="US",
                description="First posting",
            ),
            NormalizedPosting(
                posting_id="222",  # Different ID
                title="Python Developer",  # Same fingerprint
                employer="Tech Corp",
                location="San Francisco, CA",
                country="US",
                description="Reposted with different ID",
            ),
        ]

        # Act
        unique, duplicate_count = deduplicate_postings(postings)

        # Assert
        assert len(unique) == 1
        assert duplicate_count == 1

    def test_case_insensitive_fingerprint(self):
        """Verify fingerprint matching is case-insensitive."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="111",
                title="Python Developer",
                employer="Tech Corp",
                location="San Francisco, CA",
                country="US",
                description="First",
            ),
            NormalizedPosting(
                posting_id="222",
                title="python developer",  # Lowercase
                employer="TECH CORP",  # Uppercase
                location="san francisco, ca",  # Lowercase
                country="US",
                description="Second",
            ),
        ]

        # Act
        unique, duplicate_count = deduplicate_postings(postings)

        # Assert
        assert len(unique) == 1
        assert duplicate_count == 1

    def test_whitespace_trimmed_in_fingerprint(self):
        """Verify that leading/trailing whitespace is trimmed in fingerprints."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="111",
                title="Python Developer",
                employer="Tech Corp",
                location="San Francisco",
                country="US",
                description="First",
            ),
            NormalizedPosting(
                posting_id="222",
                title="  Python Developer  ",  # Extra whitespace
                employer="  Tech Corp  ",
                location="  San Francisco  ",
                country="US",
                description="Second",
            ),
        ]

        # Act
        unique, duplicate_count = deduplicate_postings(postings)

        # Assert
        assert len(unique) == 1
        assert duplicate_count == 1

    def test_different_location_not_duplicate(self):
        """Verify same title/employer but different location is NOT a duplicate."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="111",
                title="Python Developer",
                employer="Tech Corp",
                location="San Francisco, CA",
                country="US",
                description="SF office",
            ),
            NormalizedPosting(
                posting_id="222",
                title="Python Developer",
                employer="Tech Corp",
                location="New York, NY",  # Different location
                country="US",
                description="NY office",
            ),
        ]

        # Act
        unique, duplicate_count = deduplicate_postings(postings)

        # Assert
        assert len(unique) == 2
        assert duplicate_count == 0


class TestDuplicateCountTracking:
    """Tests for accurate duplicate count reporting."""

    def test_duplicate_count_tracking(self, sample_postings_with_duplicates):
        """Verify correct duplicate_count is returned."""
        # sample_postings_with_duplicates has 5 postings with 3 duplicates
        # Act
        unique, duplicate_count = deduplicate_postings(sample_postings_with_duplicates)

        # Assert
        assert len(unique) == 2  # Only 2 unique postings
        assert duplicate_count == 3  # 5 total - 2 unique = 3 duplicates

    def test_no_duplicates_returns_zero_count(self):
        """Verify zero duplicate count when all postings are unique."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id=str(i),
                title=f"Role {i}",
                employer=f"Company {i}",
                location=f"City {i}",
                country="US",
                description="Desc",
            )
            for i in range(5)
        ]

        # Act
        unique, duplicate_count = deduplicate_postings(postings)

        # Assert
        assert len(unique) == 5
        assert duplicate_count == 0

    def test_all_duplicates_except_one(self):
        """Verify count when all postings are duplicates of a single posting."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="same_id",
                title="Role",
                employer="Corp",
                location="City",
                country="US",
                description=f"Occurrence {i}",
            )
            for i in range(10)
        ]

        # Act
        unique, duplicate_count = deduplicate_postings(postings)

        # Assert
        assert len(unique) == 1
        assert duplicate_count == 9


class TestEdgeCases:
    """Tests for edge cases in deduplication."""

    def test_empty_list_returns_empty(self):
        """Verify empty input returns empty output."""
        # Arrange
        postings = []

        # Act
        unique, duplicate_count = deduplicate_postings(postings)

        # Assert
        assert unique == []
        assert duplicate_count == 0

    def test_single_posting_no_duplicates(self):
        """Verify single posting has no duplicates."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="1",
                title="Role",
                employer="Corp",
                location="City",
                country="US",
                description="Desc",
            )
        ]

        # Act
        unique, duplicate_count = deduplicate_postings(postings)

        # Assert
        assert len(unique) == 1
        assert duplicate_count == 0

    def test_missing_posting_id_uses_fingerprint_only(self):
        """Verify deduplication works with empty string posting_id using fingerprint."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="",
                title="Python Developer",
                employer="Tech Corp",
                location="SF",
                country="US",
                description="First",
            ),
            NormalizedPosting(
                posting_id="",
                title="Python Developer",
                employer="Tech Corp",
                location="SF",
                country="US",
                description="Second",
            ),
        ]

        # Act
        unique, duplicate_count = deduplicate_postings(postings)

        # Assert
        assert len(unique) == 1
        assert duplicate_count == 1
