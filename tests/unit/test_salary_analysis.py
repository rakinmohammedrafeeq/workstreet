"""Unit tests for salary analysis and compensation calculations."""

import pytest

from src.schemas import NormalizedPosting
from src.services.salary_analysis import analyze_salaries


class TestAnnualNormalization:
    """Tests for salary period normalization to annual amounts."""

    def test_annual_salary_no_normalization(self):
        """Verify annual salaries are used as-is."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="1",
                title="Developer",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=100000.0,
                salary_max=120000.0,
                salary_period="annual",
            )
        ]

        # Act
        result = analyze_salaries(postings)

        # Assert
        # Midpoint: (100000 + 120000) / 2 = 110000
        assert result["median"] == 110000.0

    def test_monthly_salary_normalized_to_annual(self):
        """Verify monthly salaries are multiplied by 12."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="1",
                title="Developer",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=8000.0,
                salary_max=10000.0,
                salary_period="monthly",
            )
        ]

        # Act
        result = analyze_salaries(postings)

        # Assert
        # Midpoint: (8000 + 10000) / 2 = 9000
        # Annual: 9000 * 12 = 108000
        assert result["median"] == 108000.0

    def test_hourly_salary_normalized_to_annual(self):
        """Verify hourly salaries are multiplied by 2080 (40hrs * 52 weeks)."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="1",
                title="Developer",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=50.0,
                salary_max=60.0,
                salary_period="hourly",
            )
        ]

        # Act
        result = analyze_salaries(postings)

        # Assert
        # Midpoint: (50 + 60) / 2 = 55
        # Annual: 55 * 2080 = 114400
        assert result["median"] == 114400.0


class TestRangeMidpoint:
    """Tests for salary range midpoint calculation."""

    def test_range_midpoint_calculated_correctly(self):
        """Verify (min + max) / 2 is used for ranges."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="1",
                title="Developer",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=100000.0,
                salary_max=140000.0,
                salary_period="annual",
            )
        ]

        # Act
        result = analyze_salaries(postings)

        # Assert
        # (100000 + 140000) / 2 = 120000
        assert result["median"] == 120000.0

    def test_only_min_salary_uses_min(self):
        """Verify that only salary_min is used when max is None."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="1",
                title="Developer",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=100000.0,
                salary_max=None,
                salary_period="annual",
            )
        ]

        # Act
        result = analyze_salaries(postings)

        # Assert
        assert result["median"] == 100000.0

    def test_only_max_salary_uses_max(self):
        """Verify that only salary_max is used when min is None."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="1",
                title="Developer",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=None,
                salary_max=120000.0,
                salary_period="annual",
            )
        ]

        # Act
        result = analyze_salaries(postings)

        # Assert
        assert result["median"] == 120000.0


class TestStatisticalCalculations:
    """Tests for median and percentile calculations."""

    def test_median_calculation_odd_count(self):
        """Verify median with odd number of values."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="1",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=100000.0,
                salary_max=100000.0,
            ),
            NormalizedPosting(
                posting_id="2",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=110000.0,
                salary_max=110000.0,
            ),
            NormalizedPosting(
                posting_id="3",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=120000.0,
                salary_max=120000.0,
            ),
        ]

        # Act
        result = analyze_salaries(postings)

        # Assert
        assert result["median"] == 110000.0

    def test_median_calculation_even_count(self):
        """Verify median with even number of values (average of middle two)."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="1",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=100000.0,
                salary_max=100000.0,
            ),
            NormalizedPosting(
                posting_id="2",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=110000.0,
                salary_max=110000.0,
            ),
            NormalizedPosting(
                posting_id="3",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=130000.0,
                salary_max=130000.0,
            ),
            NormalizedPosting(
                posting_id="4",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=140000.0,
                salary_max=140000.0,
            ),
        ]

        # Act
        result = analyze_salaries(postings)

        # Assert
        # Sorted: [100000, 110000, 130000, 140000]
        # Median: (110000 + 130000) / 2 = 120000
        assert result["median"] == 120000.0

    def test_percentile_calculation(self):
        """Verify 25th and 75th percentile calculations."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id=str(i),
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=float(i * 10000),
                salary_max=float(i * 10000),
            )
            for i in range(1, 11)  # 10000, 20000, ..., 100000
        ]

        # Act
        result = analyze_salaries(postings)

        # Assert
        # Values: [10000, 20000, 30000, 40000, 50000, 60000, 70000, 80000, 90000, 100000]
        # P25 and P75 calculations may vary slightly by implementation
        assert 25000 <= result["p25"] <= 30000
        assert 77000 <= result["p75"] <= 85000
        assert result["count"] == 10


class TestDisclosurePercentage:
    """Tests for salary disclosure percentage calculation."""

    def test_disclosure_percentage_all_have_salary(self, sample_postings):
        """Verify disclosure percentage when all postings have salary."""
        # Arrange
        postings_with_salary = [
            NormalizedPosting(
                posting_id=str(i),
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=100000.0,
                salary_max=120000.0,
            )
            for i in range(5)
        ]

        # Act
        result = analyze_salaries(postings_with_salary)

        # Assert
        assert result["disclosure_percent"] == 100.0
        assert result["count"] == 5

    def test_disclosure_percentage_partial_coverage(self):
        """Verify (with_salary / total) * 100 calculation."""
        # Arrange
        postings = [
            # 3 with salary
            NormalizedPosting(
                posting_id="1",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=100000.0,
                salary_max=120000.0,
            ),
            NormalizedPosting(
                posting_id="2",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=110000.0,
                salary_max=130000.0,
            ),
            NormalizedPosting(
                posting_id="3",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=90000.0,
                salary_max=110000.0,
            ),
            # 2 without salary
            NormalizedPosting(
                posting_id="4",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
            ),
            NormalizedPosting(
                posting_id="5",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
            ),
        ]

        # Act
        result = analyze_salaries(postings)

        # Assert
        # 3 out of 5 = 60%
        assert result["disclosure_percent"] == 60.0
        assert result["count"] == 3


class TestMissingSalaryHandling:
    """Tests for handling postings with missing or invalid salary data."""

    def test_missing_salary_excluded(self):
        """Verify postings with no salary data are excluded from calculations."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="1",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=100000.0,
                salary_max=120000.0,
            ),
            NormalizedPosting(
                posting_id="2",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                # No salary
            ),
        ]

        # Act
        result = analyze_salaries(postings)

        # Assert
        assert result["count"] == 1
        assert result["median"] == 110000.0

    def test_all_missing_salaries_returns_null_stats(self):
        """Verify that all missing salaries returns None for statistics."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="1",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
            ),
            NormalizedPosting(
                posting_id="2",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
            ),
        ]

        # Act
        result = analyze_salaries(postings)

        # Assert
        assert result["median"] is None
        assert result["p25"] is None
        assert result["p75"] is None
        assert result["count"] == 0
        assert result["disclosure_percent"] == 0.0

    def test_empty_postings_list(self):
        """Verify empty postings list returns null stats."""
        # Arrange
        postings = []

        # Act
        result = analyze_salaries(postings)

        # Assert
        assert result["median"] is None
        assert result["count"] == 0
        assert result["disclosure_percent"] == 0.0


class TestPredictedSalaryExclusion:
    """Tests for filtering out predicted salaries."""

    def test_predicted_salary_excluded(self):
        """Verify postings with is_predicted_salary=True are excluded."""
        # Arrange
        postings = [
            NormalizedPosting(
                posting_id="1",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=100000.0,
                salary_max=120000.0,
                is_predicted_salary=False,
            ),
            NormalizedPosting(
                posting_id="2",
                title="Dev",
                employer="Corp",
                location="NYC",
                country="US",
                description="Test",
                salary_min=110000.0,
                salary_max=130000.0,
                is_predicted_salary=True,  # Should be excluded
            ),
        ]

        # Act
        result = analyze_salaries(postings)

        # Assert
        assert result["count"] == 1
        assert result["median"] == 110000.0  # Only first posting

    def test_mixed_predicted_and_disclosed_salaries(self, sample_postings):
        """Verify only disclosed salaries are included when mixed with predicted."""
        # sample_postings has posting_id="1005" with predicted salary
        # Act
        result = analyze_salaries(sample_postings)

        # Assert
        # Should exclude posting 1005 (predicted) and 1004 (no salary)
        # Should include: 1001, 1002, 1003
        assert result["count"] == 3
