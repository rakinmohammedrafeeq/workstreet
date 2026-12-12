"""Job posting deduplication service."""

from ..schemas import NormalizedPosting


def deduplicate_postings(
    postings: list[NormalizedPosting],
) -> tuple[list[NormalizedPosting], int]:
    """Remove duplicate job postings using posting_id and composite fingerprints.

    Deduplication strategy:
    1. First pass: Remove by posting_id
    2. Second pass: Remove by composite fingerprint (title, employer, location)

    Args:
        postings: List of normalized postings

    Returns:
        Tuple of (unique_postings, duplicate_count)
    """
    if not postings:
        return [], 0

    seen_ids = set()
    seen_fingerprints = set()
    unique = []

    for posting in postings:
        # First check: posting_id
        if posting.posting_id and posting.posting_id in seen_ids:
            continue

        # Second check: composite fingerprint
        # Normalize to lowercase for case-insensitive comparison
        fingerprint = (
            posting.title.lower().strip(),
            posting.employer.lower().strip(),
            posting.location.lower().strip(),
        )

        if fingerprint in seen_fingerprints:
            continue

        # This posting is unique
        if posting.posting_id:
            seen_ids.add(posting.posting_id)
        seen_fingerprints.add(fingerprint)
        unique.append(posting)

    duplicate_count = len(postings) - len(unique)
    return unique, duplicate_count
