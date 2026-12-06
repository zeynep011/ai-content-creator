"""Optional interactive launcher for the existing MVP CLI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Callable, Sequence

from src.document_processor import PROJECT_ROOT
from src.knowledge_base import load_research_records
from src.pipeline import load_approved_research_records
from src.post_generation import DEFAULT_OUTPUT_DIRECTORY
from src.post_preview import create_post_preview


MYTH_CONFIGURATION = PROJECT_ROOT / "config" / "predefined_myths.json"
RESEARCH_DOCUMENT = PROJECT_ROOT / "knowledge_base" / "secondary" / "research.md"

CliRunner = Callable[[str], int]


def main(
    argv: Sequence[str] | None = None,
    *,
    input_function: Callable[[str], str] = input,
    cli_runner: CliRunner | None = None,
) -> int:
    """Run the optional menu without changing the existing CLI path."""
    del argv  # Reserved for future menu options; no options are needed yet.
    myths = _load_myths(MYTH_CONFIGURATION)
    approved_ids = _approved_myth_ids()
    _print_menu(myths, approved_ids)

    try:
        selection = input_function("Enter your selection: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nMenu cancelled.")
        return 0

    if not selection.isdigit():
        print("Please enter the number of one of the listed myths.")
        return 2

    index = int(selection) - 1
    if not 0 <= index < len(myths):
        print("Please select a number from the displayed menu.")
        return 2

    myth_id = str(myths[index]["id"])
    print(f"\nSelected: {myths[index]['statement']}")
    print("Generating Instagram draft...")

    runner = cli_runner or _run_existing_cli
    exit_code = runner(myth_id)
    if exit_code != 0:
        return exit_code

    draft_path = DEFAULT_OUTPUT_DIRECTORY / f"instagram_draft_{myth_id}.txt"
    try:
        preview_path = create_post_preview(draft_path)
    except Exception as error:
        print(f"Draft generated, but preview creation failed: {error}")
        return 1
    print(f"Preview saved for review: {preview_path}")
    return 0


def _load_myths(config_path: Path) -> list[dict[str, object]]:
    """Load menu items from the existing predefined myth configuration."""
    try:
        payload = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError(f"Could not load predefined myths from {config_path}.") from error
    myths = payload.get("myths") if isinstance(payload, dict) else None
    if not isinstance(myths, list) or not all(isinstance(item, dict) for item in myths):
        raise ValueError("Predefined myth configuration must contain a myths list.")
    return [item for item in myths if isinstance(item.get("id"), str)]


def _approved_myth_ids() -> set[str]:
    """Return myth IDs with approved or curated research records."""
    try:
        raw_records = load_research_records(RESEARCH_DOCUMENT)
        records = load_approved_research_records(raw_records)
    except Exception:
        return set()
    return {record.myth_id for record in records}


def _print_menu(myths: list[dict[str, object]], approved_ids: set[str]) -> None:
    """Print the numbered, terminal-friendly selection menu."""
    print("Growing Minds — AI Content Creator\n")
    print("Select a parenting myth:\n")
    for index, myth in enumerate(myths, start=1):
        myth_id = str(myth["id"])
        status = "Research available" if myth_id in approved_ids else "Research pending"
        print(f"{index}. {myth.get('statement', myth_id)}")
        print(f"   {status}\n")


def _run_existing_cli(myth_id: str) -> int:
    """Delegate generation to the unchanged existing CLI implementation."""
    from src.main import main as existing_cli_main

    return existing_cli_main(["--myth-id", myth_id])


if __name__ == "__main__":
    raise SystemExit(main())
