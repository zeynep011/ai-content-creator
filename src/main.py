"""Command-line entry point for the content creation pipeline."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from dotenv import load_dotenv

from src.document_processor import PROJECT_ROOT, load_knowledge_bases
from src.knowledge_base import load_research_records
from src.pipeline import load_approved_research_records, run_content_pipeline
from src.schemas import MythDefinition


DEFAULT_MYTH_CONFIGURATION = PROJECT_ROOT / "config" / "predefined_myths.json"
DEFAULT_RESEARCH_DOCUMENT = (
    PROJECT_ROOT / "knowledge_base" / "secondary" / "research.md"
)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the core brief-to-caption path for a predefined myth."""
    parser = argparse.ArgumentParser(
        description="Generate an evidence-grounded Instagram draft for review."
    )
    parser.add_argument(
        "--myth-id",
        required=True,
        help="Predefined myth ID to use, for example M-001.",
    )
    parser.add_argument(
        "--user-request",
        default="Create an educational Instagram post from this brief.",
        help="Optional direction for the generated post.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Draft output path (defaults to outputs/instagram_draft_<myth-id>.txt).",
    )
    args = parser.parse_args(argv)

    load_dotenv(PROJECT_ROOT / ".env")
    try:
        knowledge_bases = load_knowledge_bases()
        myth = _load_predefined_myth(args.myth_id, DEFAULT_MYTH_CONFIGURATION)
        raw_research = load_research_records(DEFAULT_RESEARCH_DOCUMENT)
        research_records = load_approved_research_records(raw_research)
        if not research_records:
            raise ValueError(
                "No approved scientific research records are available. "
                "Review and curate research before generating content."
            )

        primary = knowledge_bases["primary"]
        brand_context = "\n\n".join(
            primary[path].content
            for path in ("brand_guidelines.md", "product_specs.md")
        )
        reference_paths = sorted(
            path
            for path in primary
            if path.startswith("past_content/")
        )
        editorial_reference = primary[reference_paths[0]].content

        result = run_content_pipeline(
            myth,
            research_records,
            brand_context,
            user_request=args.user_request,
            editorial_reference_status=(
                "Hypothetical style-only reference; it is not scientific evidence."
            ),
            editorial_reference=editorial_reference,
            output_path=args.output,
        )
    except Exception as error:
        print(f"Pipeline stopped: {error}")
        return 1

    print(f"Draft saved for {myth.id}: {result.output_path}")
    print("The draft is for human review and has not been published.")
    return 0


def _load_predefined_myth(myth_id: str, config_path: Path) -> MythDefinition:
    """Load one myth definition from the separate predefined myth config."""
    try:
        payload = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError(
            f"Could not load predefined myths from {config_path}."
        ) from error

    myths = payload.get("myths") if isinstance(payload, dict) else None
    if not isinstance(myths, list):
        raise ValueError("Predefined myth configuration must contain a myths list.")
    for entry in myths:
        if isinstance(entry, dict) and entry.get("id") == myth_id:
            return MythDefinition.model_validate(entry)
    available_ids = [
        entry["id"]
        for entry in myths
        if isinstance(entry, dict) and isinstance(entry.get("id"), str)
    ]
    raise ValueError(
        f"Unknown predefined myth ID {myth_id!r}. Available IDs: "
        + ", ".join(available_ids)
    )


if __name__ == "__main__":
    raise SystemExit(main())
