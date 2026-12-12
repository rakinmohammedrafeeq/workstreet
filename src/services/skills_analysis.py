"""Skill extraction and aggregation service using LLM."""

from langchain_google_genai import ChatGoogleGenerativeAI

from ..config import config
from ..schemas import (
    BatchAnalysisResult,
    BatchSkillExtraction,
    NormalizedPosting,
    SkillFrequency,
)

# Skill normalization aliases
SKILL_ALIASES = {
    "js": "JavaScript",
    "k8s": "Kubernetes",
    "postgres": "PostgreSQL",
    "react.js": "React",
    "node.js": "Node.js",
    "ts": "TypeScript",
    "py": "Python",
    "tf": "TensorFlow",
    "aws lambda": "AWS",
    "amazon web services": "AWS",
    "scikit-learn": "Scikit-Learn",
    "sklearn": "Scikit-Learn",
    "pandas": "Pandas",
    "numpy": "NumPy",
}


def extract_skills_batch(
    postings: list[NormalizedPosting], batch_id: int
) -> BatchAnalysisResult:
    """Extract skills from a batch of job postings using LLM with structured output.

    Args:
        postings: List of normalized postings to analyze
        batch_id: Identifier for this batch

    Returns:
        BatchAnalysisResult with skill extractions
    """
    if not postings:
        return BatchAnalysisResult(
            batch_id=batch_id,
            postings_analyzed=0,
            skill_extractions=[],
            notes="Empty batch",
        )

    # Initialize LLM with structured output
    llm = ChatGoogleGenerativeAI(
        model=config.GEMINI_MODEL,
        google_api_key=config.GOOGLE_API_KEY,
        temperature=0.0,
    )

    # Prepare batch extraction schema
    # We'll extract skills one posting at a time for better accuracy
    extractions = []

    for posting in postings:
        try:
            # Create a focused prompt for skill extraction
            prompt = f"""Extract all technical skills, tools, technologies, and frameworks mentioned in this job description.

Job Title: {posting.title}
Company: {posting.employer}

Description:
{posting.description[:2000]}

Extract distinct skills as a list. Include:
- Programming languages (Python, JavaScript, Java, etc.)
- Frameworks and libraries (React, Django, TensorFlow, etc.)
- Tools and platforms (Docker, Kubernetes, AWS, Git, etc.)
- Databases (PostgreSQL, MongoDB, MySQL, etc.)
- Methodologies (Agile, Scrum, CI/CD, etc.)

Return only the skill names, without descriptions or categories."""

            # Use text-based extraction and parse the response
            response = llm.invoke(prompt)
            skills_text = response.content

            # Parse skills from response (assuming newline or comma-separated)
            skills = []
            if skills_text:
                # Try to split by newlines first, then commas
                if "\n" in skills_text:
                    skills = [
                        s.strip().strip("-•*").strip()
                        for s in skills_text.split("\n")
                        if s.strip()
                    ]
                else:
                    skills = [s.strip() for s in skills_text.split(",") if s.strip()]

                # Clean and filter skills
                skills = [
                    s
                    for s in skills
                    if s
                    and len(s) > 1
                    and not s.lower().startswith("skill")
                    and not s.lower().startswith("note")
                ]

            extraction = BatchSkillExtraction(
                posting_id=posting.posting_id, skills=skills
            )
            extractions.append(extraction)

        except Exception:
            # Log error and continue
            extraction = BatchSkillExtraction(posting_id=posting.posting_id, skills=[])
            extractions.append(extraction)

    return BatchAnalysisResult(
        batch_id=batch_id,
        postings_analyzed=len(postings),
        skill_extractions=extractions,
        notes=f"Batch {batch_id} completed",
    )


def aggregate_skills(
    batch_results: list[BatchAnalysisResult],
) -> list[SkillFrequency]:
    """Aggregate skills across all batches and compute frequencies.

    Args:
        batch_results: List of batch analysis results

    Returns:
        List of SkillFrequency objects sorted by frequency descending
    """
    # Track skills per posting to count each skill once per posting
    skill_postings = {}  # skill -> set of posting_ids

    for batch in batch_results:
        for extraction in batch.skill_extractions:
            posting_id = extraction.posting_id
            for skill in extraction.skills:
                # Normalize skill name
                normalized = normalize_skill(skill)
                if not normalized:
                    continue

                if normalized not in skill_postings:
                    skill_postings[normalized] = set()
                skill_postings[normalized].add(posting_id)

    # Compute total postings analyzed
    total_postings = sum(batch.postings_analyzed for batch in batch_results)
    if total_postings == 0:
        return []

    # Build SkillFrequency objects
    skill_frequencies = []
    for skill, posting_ids in skill_postings.items():
        count = len(posting_ids)
        percentage = (count / total_postings) * 100

        skill_freq = SkillFrequency(
            skill=skill,
            count=count,
            percentage=round(percentage, 1),
            supporting_posting_ids=list(posting_ids),
        )
        skill_frequencies.append(skill_freq)

    # Sort by frequency descending
    skill_frequencies.sort(key=lambda x: x.count, reverse=True)

    return skill_frequencies


def normalize_skill(skill: str) -> str:
    """Normalize skill name using aliases and standard formatting.

    Args:
        skill: Raw skill name

    Returns:
        Normalized skill name, or empty string if invalid
    """
    if not skill or not skill.strip():
        return ""

    # Trim whitespace
    skill = skill.strip()
    
    # Lowercase for lookup
    skill_lower = skill.lower()

    # Check aliases
    if skill_lower in SKILL_ALIASES:
        return SKILL_ALIASES[skill_lower]

    # Title case for consistency
    # Keep common acronyms uppercase
    uppercase_terms = {
        "api",
        "aws",
        "gcp",
        "sql",
        "nosql",
        "rest",
        "graphql",
        "html",
        "css",
        "ui",
        "ux",
        "ci",
        "cd",
        "ml",
        "ai",
        "nlp",
        "etl",
        "seo",
        "crm",
        "erp",
        "saas",
        "iot",
        "ar",
        "vr",
    }

    if skill_lower in uppercase_terms:
        return skill_lower.upper()

    # Otherwise, title case
    return skill.title()
