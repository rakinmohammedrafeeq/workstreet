"""Run from the project root with real credentials. Do not replace samples on failure."""

import json
import sys
from pathlib import Path
from uuid import uuid4

from langgraph.types import Command

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))

from src.config import config  # noqa: E402
from src.graph import build_graph  # noqa: E402
from src.schemas import MarketBrief  # noqa: E402
from src.services.exporters import export_json, export_markdown  # noqa: E402


def generate(graph, request, currency, ambiguous):
    run = {"configurable": {"thread_id": str(uuid4())}}
    state = graph.invoke({"original_request": request, "currency": currency}, run)
    if ambiguous:
        questions = state.get("clarification_questions", [])
        if len(questions) != 3 or not graph.get_state(run).next:
            raise ValueError("Expected the discipline, city and seniority questions")
        answers = dict(
            zip(questions, ["Software engineering", "Austin, Texas, USA", "Mid-level"], strict=True)
        )
        state = graph.invoke(Command(resume={"answers": answers}), run)
        if state.get("clarification_answers") != answers:
            raise ValueError("The answers were not retained")
    elif graph.get_state(run).next:
        raise ValueError("The clear example unexpectedly requested clarification")
    if not state.get("unique_postings") or not state.get("market_brief"):
        raise ValueError("No real job evidence. Check model availability and provider access")
    return state


def save(folder, state):
    target = root / "samples" / folder
    target.mkdir(parents=True, exist_ok=True)
    brief = MarketBrief.model_validate(state["market_brief"])

    def write(name, data):
        (target / name).write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

    write("request.json", {"request": state["original_request"], "currency": state["currency"]})
    write("run_metadata.json", brief.metadata.model_dump(mode="json"))
    write(
        "sources.json",
        [
            {k: p.get(k) for k in ("posting_id", "title", "employer", "posting_date", "source_url")}
            for p in state["unique_postings"]
        ],
    )
    if brief.metadata.clarification_qa:
        write(
            "clarifications.json",
            {
                "questions": state["clarification_questions"],
                "answers": brief.metadata.clarification_qa,
            },
        )
    export_json(brief, target / "brief.json")
    export_markdown(brief, target / "brief.md")
    if brief.metadata.clarification_qa:
        with (target / "brief.md").open("a", encoding="utf-8") as f:
            f.write("\n## Clarifications\n")
            for question, answer in brief.metadata.clarification_qa.items():
                f.write(f"\n- {question} {answer}\n")
    print(folder, brief.metadata.analyzed_posting_count, "postings")


def main():
    if config.validate():
        sys.exit("Missing configuration: " + ", ".join(config.validate()))
    graph = build_graph()
    try:
        direct = generate(graph, "Data Analyst, Bangalore", "INR", False)
        clarified = generate(graph, "Engineer, Texas", "USD", True)
    except Exception as exc:
        sys.exit(f"Samples unchanged ({type(exc).__name__}). Check model, quota and job provider.")
    save("clear_request", direct)
    save("ambiguous_request", clarified)


if __name__ == "__main__":
    main()
