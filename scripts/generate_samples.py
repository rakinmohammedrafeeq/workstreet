"""Generate real sample runs for workstreet documentation.

This script executes the graph with predefined sample requests and saves
complete outputs to the samples/ directory.

Usage:
    python scripts/generate_samples.py

Requirements:
    - Valid API keys in .env (GOOGLE_API_KEY, ADZUNA_APP_ID, ADZUNA_APP_KEY)
    - All dependencies installed (pip install -r requirements.txt)
"""

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from langgraph.types import Command

from config import config
from graph import build_graph
from services.exporters import export_to_json, export_to_markdown


def save_sample(
    sample_name: str,
    request: str,
    currency: str,
    thread_id: str,
    final_state: dict,
    clarifications: dict | None = None,
    execution_time: float | None = None,
):
    """Save sample outputs to the samples directory.

    Args:
        sample_name: Name of the sample directory (e.g., 'clear_request')
        request: Original user request
        currency: Currency code
        thread_id: Graph thread ID
        final_state: Final graph state
        clarifications: Q&A dict if clarification was needed
        execution_time: Total execution time in seconds
    """
    sample_dir = Path(__file__).parent.parent / "samples" / sample_name
    sample_dir.mkdir(parents=True, exist_ok=True)

    # Save request.json
    request_data = {
        "request": request,
        "currency": currency,
        "submitted_at": datetime.now(timezone.utc).isoformat(),
        "user_preferences": {
            "seniority": None,
            "employment_type": "full_time",
        },
    }
    with open(sample_dir / "request.json", "w") as f:
        json.dump(request_data, f, indent=2)

    # Save clarifications.json if applicable
    if clarifications:
        with open(sample_dir / "clarifications.json", "w") as f:
            json.dump(clarifications, f, indent=2)

    # Save run_metadata.json
    metadata = {
        "thread_id": thread_id,
        "clarification_needed": bool(clarifications),
        "clarification_qa": clarifications.get("answers", {}) if clarifications else {},
        "search_attempts": final_state.get("search_attempt", 0) + 1,
        "total_postings_fetched": len(final_state.get("raw_postings", [])),
        "duplicates_removed": final_state.get("duplicate_count", 0),
        "relevant_postings": len(final_state.get("unique_postings", [])),
        "analyzed_postings": final_state.get("analyzed_posting_count", 0),
        "execution_time_seconds": execution_time,
        "api_errors": final_state.get("api_errors", []),
    }
    with open(sample_dir / "run_metadata.json", "w") as f:
        json.dump(metadata, f, indent=2)

    # Save brief.json and brief.md
    if final_state.get("market_brief"):
        brief_json = export_to_json(final_state["market_brief"])
        with open(sample_dir / "brief.json", "w") as f:
            f.write(brief_json)

        brief_md = export_to_markdown(final_state["market_brief"])
        with open(sample_dir / "brief.md", "w") as f:
            f.write(brief_md)

    print(f"✅ Saved sample to {sample_dir}")


def run_clear_request_sample(app):
    """Generate the clear request sample: Data Analyst, Bangalore."""
    print("\n" + "=" * 60)
    print("SAMPLE 1: Clear Request (Data Analyst, Bangalore)")
    print("=" * 60)

    request = "Data Analyst, Bangalore"
    currency = "INR"
    thread_id = f"sample-clear-{int(time.time())}"

    print(f"Request: {request}")
    print(f"Currency: {currency}")
    print(f"Thread ID: {thread_id}")

    start_time = time.time()

    try:
        # Run the graph
        result = app.invoke(
            {"original_request": request, "currency": currency},
            config={"configurable": {"thread_id": thread_id}},
        )

        execution_time = time.time() - start_time
        print(f"✅ Execution completed in {execution_time:.2f}s")

        # Save outputs
        save_sample(
            sample_name="clear_request",
            request=request,
            currency=currency,
            thread_id=thread_id,
            final_state=result,
            clarifications=None,
            execution_time=execution_time,
        )

        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback

        traceback.print_exc()
        return False


def run_ambiguous_request_sample(app):
    """Generate the ambiguous request sample: Engineer, Texas."""
    print("\n" + "=" * 60)
    print("SAMPLE 2: Ambiguous Request (Engineer, Texas)")
    print("=" * 60)

    request = "Engineer, Texas"
    currency = "USD"
    thread_id = f"sample-ambiguous-{int(time.time())}"

    print(f"Request: {request}")
    print(f"Currency: {currency}")
    print(f"Thread ID: {thread_id}")

    start_time = time.time()

    try:
        # Run the graph - should trigger interrupt
        result = app.invoke(
            {"original_request": request, "currency": currency},
            config={"configurable": {"thread_id": thread_id}},
        )

        # Check if interrupted
        if result.get("is_ambiguous") and result.get("clarification_questions"):
            print("\n🔔 Clarification interrupt triggered")
            questions = result["clarification_questions"]
            for i, q in enumerate(questions, 1):
                print(f"  {i}. {q}")

            # Simulate user answers
            answers = {
                "discipline": "Software Engineering",
                "location": "Austin",
                "seniority": "Mid-level",
            }
            print("\nSimulated user answers:")
            for key, value in answers.items():
                print(f"  - {key}: {value}")

            # Resume the graph
            print("\n▶️  Resuming graph with answers...")
            result = app.invoke(
                None,
                config={"configurable": {"thread_id": thread_id}},
                command=Command(resume=answers),
            )

            clarifications = {
                "questions": questions,
                "answers": answers,
                "refined_request": "Mid-level Software Engineer, Austin, Texas",
            }
        else:
            print("⚠️  Warning: Expected clarification interrupt but didn't get one")
            clarifications = None

        execution_time = time.time() - start_time
        print(f"✅ Execution completed in {execution_time:.2f}s")

        # Save outputs
        save_sample(
            sample_name="ambiguous_request",
            request=request,
            currency=currency,
            thread_id=thread_id,
            final_state=result,
            clarifications=clarifications,
            execution_time=execution_time,
        )

        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback

        traceback.print_exc()
        return False


def main():
    """Main execution function."""
    print("workstreet Sample Generation")
    print("=" * 60)

    # Validate configuration
    missing = config.validate()
    if missing:
        print("❌ Missing required API keys:")
        for key in missing:
            print(f"  - {key}")
        print("\nAdd these to your .env file and try again.")
        sys.exit(1)

    print("✅ Configuration valid")

    # Build the graph
    print("🔧 Building graph...")
    app = build_graph()
    print("✅ Graph built successfully")

    # Run samples
    success_count = 0

    if run_clear_request_sample(app):
        success_count += 1

    if run_ambiguous_request_sample(app):
        success_count += 1

    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"✅ Successfully generated {success_count}/2 samples")

    if success_count == 2:
        print("\n🎉 All samples generated successfully!")
        print("Check the samples/ directory for outputs.")
    else:
        print("\n⚠️  Some samples failed. Check errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
