"""Pytest configuration and shared fixtures."""

import pytest

from src.schemas import NormalizedPosting
from tests.fixtures.mock_responses import (
    MOCK_ADZUNA_RESPONSE,
    MOCK_CLARITY_AMBIGUOUS,
    MOCK_CLARITY_CLEAR,
    MOCK_SEARCH_PLAN,
    MOCK_SKILL_EXTRACTION_RESPONSES,
)


@pytest.fixture
def mock_adzuna_response():
    """Mock Adzuna API response with diverse job postings."""
    return MOCK_ADZUNA_RESPONSE


@pytest.fixture
def sample_postings():
    """Sample normalized postings for testing (3-5 varied postings)."""
    return [
        NormalizedPosting(
            posting_id="1001",
            title="Senior Python Developer",
            employer="Tech Corp",
            location="San Francisco, CA",
            country="US",
            posting_date="2024-01-15",
            description="Python developer with Django and Docker experience.",
            salary_min=120000.0,
            salary_max=160000.0,
            salary_currency="USD",
            salary_period="annual",
            is_predicted_salary=False,
            employment_type="full_time",
        ),
        NormalizedPosting(
            posting_id="1002",
            title="Python Engineer",
            employer="StartupCo",
            location="New York, NY",
            country="US",
            posting_date="2024-01-14",
            description="Python engineer for backend services.",
            salary_min=100000.0,
            salary_max=140000.0,
            salary_currency="USD",
            salary_period="annual",
            is_predicted_salary=False,
            employment_type="full_time",
        ),
        NormalizedPosting(
            posting_id="1003",
            title="Backend Developer",
            employer="MegaCorp Inc",
            location="Austin, TX",
            country="US",
            posting_date="2024-01-13",
            description="Backend developer with Python and Flask.",
            salary_min=5000.0,  # Monthly salary
            salary_max=7000.0,
            salary_currency="USD",
            salary_period="monthly",
            is_predicted_salary=False,
            employment_type="full_time",
        ),
        NormalizedPosting(
            posting_id="1004",
            title="Python Developer",
            employer="WebSolutions",
            location="Seattle, WA",
            country="US",
            posting_date="2024-01-12",
            description="Full stack Python developer.",
            # No salary data
            employment_type="full_time",
        ),
        NormalizedPosting(
            posting_id="1005",
            title="Data Engineer",
            employer="DataTech",
            location="Boston, MA",
            country="US",
            posting_date="2024-01-11",
            description="Data engineer with Python and Spark.",
            salary_min=110000.0,
            salary_max=150000.0,
            salary_currency="USD",
            salary_period="annual",
            is_predicted_salary=True,  # Predicted salary - should be excluded
            employment_type="full_time",
        ),
    ]


@pytest.fixture
def sample_postings_with_duplicates():
    """Sample postings containing duplicates for deduplication testing."""
    return [
        NormalizedPosting(
            posting_id="2001",
            title="Python Developer",
            employer="Tech Corp",
            location="San Francisco, CA",
            country="US",
            description="Python role at Tech Corp.",
        ),
        NormalizedPosting(
            posting_id="2001",  # Duplicate ID
            title="Python Developer",
            employer="Tech Corp",
            location="San Francisco, CA",
            country="US",
            description="Same posting, duplicate ID.",
        ),
        NormalizedPosting(
            posting_id="2002",
            title="Python Developer",  # Same fingerprint as 2001
            employer="Tech Corp",
            location="San Francisco, CA",
            country="US",
            description="Different description but same fingerprint.",
        ),
        NormalizedPosting(
            posting_id="2003",
            title="Data Engineer",
            employer="DataCo",
            location="New York, NY",
            country="US",
            description="Unique posting.",
        ),
        NormalizedPosting(
            posting_id="2004",
            title="data engineer",  # Case-insensitive duplicate
            employer="DATACO",
            location="New York, NY",
            country="US",
            description="Case variant of 2003.",
        ),
    ]


@pytest.fixture
def mock_llm_skill_responses():
    """Mock LLM responses for skill extraction."""
    return MOCK_SKILL_EXTRACTION_RESPONSES


@pytest.fixture
def mock_clarity_clear():
    """Mock LLM response for clear request assessment."""
    return MOCK_CLARITY_CLEAR


@pytest.fixture
def mock_clarity_ambiguous():
    """Mock LLM response for ambiguous request assessment."""
    return MOCK_CLARITY_AMBIGUOUS


@pytest.fixture
def mock_search_plan():
    """Mock search plan structure."""
    return MOCK_SEARCH_PLAN


@pytest.fixture
def clear_state():
    """Mock GraphState for a clear request."""
    return {
        "original_request": "I need a Python developer in San Francisco",
        "is_ambiguous": False,
        "clarification_questions": [],
        "clarification_answers": {},
        "search_attempt": 0,
        "max_retries": 2,
        "unique_postings": [],
        "warnings": [],
        "api_errors": [],
    }


@pytest.fixture
def ambiguous_state():
    """Mock GraphState for an ambiguous request."""
    return {
        "original_request": "Need someone technical",
        "is_ambiguous": True,
        "clarification_questions": ["What specific role?", "Which location?"],
        "clarification_answers": {},
        "search_attempt": 0,
        "max_retries": 2,
        "unique_postings": [],
        "warnings": [],
        "api_errors": [],
    }


@pytest.fixture
def sufficient_postings_state(sample_postings):
    """Mock GraphState with sufficient postings (25+ postings)."""
    # Create 25 postings by repeating sample_postings
    many_postings = []
    for i in range(25):
        posting = NormalizedPosting(
            posting_id=f"post_{i}",
            title=f"Python Developer {i}",
            employer=f"Company {i}",
            location="San Francisco, CA",
            country="US",
            description=f"Description {i}",
        )
        many_postings.append(posting)

    return {
        "original_request": "Python developer in SF",
        "is_ambiguous": False,
        "search_attempt": 1,
        "max_retries": 2,
        "unique_postings": [p.model_dump() for p in many_postings],
        "warnings": [],
        "api_errors": [],
    }


@pytest.fixture
def insufficient_postings_state():
    """Mock GraphState with insufficient postings (<20 postings)."""
    few_postings = []
    for i in range(10):
        posting = NormalizedPosting(
            posting_id=f"post_{i}",
            title=f"Python Developer {i}",
            employer=f"Company {i}",
            location="San Francisco, CA",
            country="US",
            description=f"Description {i}",
        )
        few_postings.append(posting)

    return {
        "original_request": "Rare job role",
        "is_ambiguous": False,
        "search_attempt": 1,
        "max_retries": 2,
        "unique_postings": [p.model_dump() for p in few_postings],
        "warnings": [],
        "api_errors": [],
    }


@pytest.fixture
def max_retries_state():
    """Mock GraphState at maximum retry attempts."""
    few_postings = []
    for i in range(5):
        posting = NormalizedPosting(
            posting_id=f"post_{i}",
            title=f"Niche Role {i}",
            employer=f"Company {i}",
            location="Remote",
            country="US",
            description=f"Description {i}",
        )
        few_postings.append(posting)

    return {
        "original_request": "Very rare niche role",
        "is_ambiguous": False,
        "search_attempt": 2,  # At max_retries
        "max_retries": 2,
        "unique_postings": [p.model_dump() for p in few_postings],
        "warnings": ["Limited postings found after multiple attempts"],
        "api_errors": [],
    }
