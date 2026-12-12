"""Unit tests for graph conditional routing logic."""

import pytest

from src.graph import route_after_clarity, route_after_sufficiency


class TestClarityRouting:
    """Tests for route_after_clarity conditional routing."""

    def test_clear_request_routes_to_planning(self, clear_state):
        """Verify that clear requests route directly to plan_search."""
        # Arrange
        state = clear_state
        state["is_ambiguous"] = False

        # Act
        next_node = route_after_clarity(state)

        # Assert
        assert next_node == "plan_search"

    def test_ambiguous_request_routes_to_clarification(self, ambiguous_state):
        """Verify that ambiguous requests route to clarify_request."""
        # Arrange
        state = ambiguous_state
        state["is_ambiguous"] = True

        # Act
        next_node = route_after_clarity(state)

        # Assert
        assert next_node == "clarify_request"

    def test_missing_ambiguity_flag_defaults_to_plan(self):
        """Verify that missing is_ambiguous flag defaults to planning."""
        # Arrange
        state = {}

        # Act
        next_node = route_after_clarity(state)

        # Assert
        assert next_node == "plan_search"


class TestSufficiencyRouting:
    """Tests for route_after_sufficiency conditional routing."""

    def test_sufficient_postings_routes_to_analysis(self, sufficient_postings_state):
        """Verify that sufficient postings (20+) route to analyze_market."""
        # Arrange
        state = sufficient_postings_state
        # State has 25 postings

        # Act
        next_node = route_after_sufficiency(state)

        # Assert
        assert next_node == "analyze_market"

    def test_insufficient_postings_routes_to_broadening(
        self, insufficient_postings_state
    ):
        """Verify that insufficient postings (<20) route to broaden_search."""
        # Arrange
        state = insufficient_postings_state
        # State has 10 postings, attempt 1 of 2

        # Act
        next_node = route_after_sufficiency(state)

        # Assert
        assert next_node == "broaden_search"

    def test_max_retries_reached_proceeds_to_analysis(self, max_retries_state):
        """Verify that max retries forces progression to analyze_market."""
        # Arrange
        state = max_retries_state
        # State has only 5 postings but is at max_retries (2)

        # Act
        next_node = route_after_sufficiency(state)

        # Assert
        # Should proceed to analysis despite insufficient postings
        assert next_node == "analyze_market"

    def test_exactly_at_threshold_routes_to_analysis(self):
        """Verify that exactly 20 postings (MIN_POSTINGS_THRESHOLD) routes to analysis."""
        # Arrange
        from src.config import config

        postings = [
            {"posting_id": f"p{i}"} for i in range(config.MIN_POSTINGS_THRESHOLD)
        ]
        state = {
            "unique_postings": postings,
            "search_attempt": 0,
            "max_retries": 2,
        }

        # Act
        next_node = route_after_sufficiency(state)

        # Assert
        assert next_node == "analyze_market"

    def test_one_below_threshold_routes_to_broadening(self):
        """Verify that 19 postings (one below threshold) routes to broaden_search."""
        # Arrange
        from src.config import config

        postings = [
            {"posting_id": f"p{i}"} for i in range(config.MIN_POSTINGS_THRESHOLD - 1)
        ]
        state = {
            "unique_postings": postings,
            "search_attempt": 0,
            "max_retries": 2,
        }

        # Act
        next_node = route_after_sufficiency(state)

        # Assert
        assert next_node == "broaden_search"

    def test_empty_postings_first_attempt_routes_to_broadening(self):
        """Verify that zero postings on first attempt routes to broaden_search."""
        # Arrange
        state = {
            "unique_postings": [],
            "search_attempt": 0,
            "max_retries": 2,
        }

        # Act
        next_node = route_after_sufficiency(state)

        # Assert
        assert next_node == "broaden_search"

    def test_empty_postings_max_retries_proceeds_to_analysis(self):
        """Verify that zero postings at max retries still proceeds to analysis."""
        # Arrange
        state = {
            "unique_postings": [],
            "search_attempt": 2,
            "max_retries": 2,
        }

        # Act
        next_node = route_after_sufficiency(state)

        # Assert
        assert next_node == "analyze_market"
