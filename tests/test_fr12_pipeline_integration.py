"""Mocked end-to-end tests for the FR-12 CLI pipeline."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from src import content_pipeline, main as cli, post_generation
from src.schemas import MythDefinition


MYTH = MythDefinition(
    id="M-001",
    category="Praise and Motivation",
    statement="Praising children for being smart makes them more motivated to learn.",
    search_keywords=["intelligence praise", "child motivation"],
)
SOURCE_ID = "PMID:9686450"
AGE_GROUP = "Children aged 10-11 in the cited study."


def raw_research_record(*, myth_id: str = "M-001") -> dict[str, object]:
    """Return a curated Markdown-shaped research record for the CLI loader."""
    return {
        "source_id": SOURCE_ID,
        "myth_id": myth_id,
        "title": "Praise and children's motivation",
        "authors": "A. Researcher; B. Researcher",
        "publication_year": "1998",
        "doi": "10.1037/example",
        "pmid": "9686450",
        "source_url": "https://example.org/research",
        "abstract_or_excerpt": "Reviewed abstract.",
        "research_findings": "The study found a context-specific association.",
        "research_limitations": "The sample was limited to older children.",
        "evidence_type": "Experimental study",
        "relevant_age_group": AGE_GROUP,
        "retrieval_date": "2026-12-04",
        "curation_status": "Approved",
    }


def brief_response(*, sufficient: bool = True) -> dict[str, object]:
    """Return a valid brief response tied to the mocked research record."""
    return {
        "myth_id": MYTH.id,
        "myth_statement": MYTH.statement,
        "target_audience": "Parents and caregivers of children aged 3-12",
        "applicable_age_group": AGE_GROUP,
        "evidence_assessment": {
            "category": (
                "partially_supported" if sufficient else "insufficient_evidence"
            ),
            "summary": "The available findings have important age and context limits.",
            "source_ids": [SOURCE_ID],
            "limitations": ["The findings do not cover all children aged 3-12."],
            "applicable_age_group": AGE_GROUP,
            "evidence_sufficient": sufficient,
        },
        "scientific_findings": ["The study found a context-specific association."],
        "research_limitations": ["The sample was limited to older children."],
        "source_ids": [SOURCE_ID],
        "suggested_content_angle": "Discuss how praise may frame a challenge.",
        "practice_perspective": "Use curious, non-judgmental language.",
    }


def post_response() -> dict[str, object]:
    """Return a valid draft response tied to the mocked brief."""
    return {
        "headline": "What does praise tell a child?",
        "caption": (
            "Praise can shape how children approach a challenge. "
            "The evidence here is limited to the ages and setting studied.\n\n"
            "This content is educational and does not constitute clinical advice."
        ),
        "hashtags": ["#Parenting", "#ChildPsychology", "#Learning"],
        "source_ids": [SOURCE_ID],
    }


def configure_cli(
    monkeypatch: pytest.MonkeyPatch,
    research_records: list[dict[str, object]],
    responses: list[dict[str, object]],
) -> list[tuple[str, str]]:
    """Stub file inputs and both model calls while keeping real CLI orchestration."""
    monkeypatch.setattr(cli, "load_dotenv", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(cli, "load_knowledge_bases", lambda: {
        "primary": {
            "brand_guidelines.md": SimpleNamespace(content="Brand context."),
            "product_specs.md": SimpleNamespace(content="Practice context."),
            "past_content/reference.md": SimpleNamespace(
                content="Hypothetical style-only reference."
            ),
        },
        "secondary": {},
    })
    monkeypatch.setattr(
        cli, "_load_predefined_myth", lambda _myth_id, _path: MYTH
    )
    monkeypatch.setattr(
        cli, "load_research_records", lambda _path: research_records
    )

    calls: list[tuple[str, str]] = []
    response_json = iter(json.dumps(response) for response in responses)

    def fake_generate_structured(
        system_message: str,
        user_message: str,
        response_model: type,
    ):
        calls.append((system_message, user_message))
        return response_model.model_validate_json(next(response_json))

    monkeypatch.setattr(
        content_pipeline, "generate_structured", fake_generate_structured
    )
    monkeypatch.setattr(
        post_generation, "generate_structured", fake_generate_structured
    )
    return calls


def test_cli_generates_and_saves_a_validated_draft_end_to_end(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    output_path = tmp_path / "instagram-draft.txt"
    calls = configure_cli(
        monkeypatch,
        [raw_research_record()],
        [brief_response(), post_response()],
    )

    exit_code = cli.main(
        ["--myth-id", MYTH.id, "--output", str(output_path)]
    )

    saved_draft = output_path.read_text(encoding="utf-8")
    assert exit_code == 0
    assert len(calls) == 2
    assert "What does praise tell a child?" in saved_draft
    assert "Status: draft" in saved_draft
    assert SOURCE_ID in saved_draft
    assert "Draft saved for M-001" in capsys.readouterr().out


def test_cli_stops_when_no_research_matches_before_caption_generation(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    output_path = tmp_path / "instagram-draft.txt"
    calls = configure_cli(
        monkeypatch,
        [raw_research_record(myth_id="M-002")],
        [brief_response(), post_response()],
    )

    exit_code = cli.main(
        ["--myth-id", MYTH.id, "--output", str(output_path)]
    )

    assert exit_code == 1
    assert calls == []
    assert not output_path.exists()
    assert "No research records are available for myth M-001" in capsys.readouterr().out


def test_cli_stops_when_brief_assesses_evidence_as_insufficient(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    output_path = tmp_path / "instagram-draft.txt"
    calls = configure_cli(
        monkeypatch,
        [raw_research_record()],
        [brief_response(sufficient=False), post_response()],
    )

    exit_code = cli.main(
        ["--myth-id", MYTH.id, "--output", str(output_path)]
    )

    assert exit_code == 1
    assert len(calls) == 1
    assert not output_path.exists()
    assert "Evidence is insufficient" in capsys.readouterr().out
