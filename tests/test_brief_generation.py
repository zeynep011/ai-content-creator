"""Tests for FR-08 structured content brief generation."""

import json

import pytest

from src.content_pipeline import (
    InsufficientEvidenceError,
    InvalidBriefResponseError,
    NoRelevantResearchError,
    build_content_brief,
)
from src.schemas import MythDefinition, ResearchRecord


MYTH = MythDefinition(
    id="M-001",
    category="Praise and Motivation",
    statement="Praising children for being smart makes them more motivated.",
    search_keywords=["intelligence praise", "child motivation"],
)


def research_record(**overrides: object) -> ResearchRecord:
    """Create a valid M-001 research record with optional overrides."""
    values: dict[str, object] = {
        "stable_source_id": "PMID:9686450",
        "myth_id": "M-001",
        "article_title": "Praise for intelligence can undermine motivation",
        "authors": ["Claudia M. Mueller", "Carol S. Dweck"],
        "publication_year": 1998,
        "doi": "10.1037/0022-3514.75.1.33",
        "pmid": "9686450",
        "findings": "Fixed-ability praise affected responses to setbacks.",
        "limitations": "The comparison concerned fifth-grade students.",
        "evidence_type": "Experimental research",
        "relevant_age_group": "Approximately ages 10-11",
    }
    values.update(overrides)
    return ResearchRecord(**values)


def brief_data(**overrides: object) -> dict[str, object]:
    """Return a valid generated brief, allowing a field to be overridden."""
    brief: dict[str, object] = {
        "myth_id": "M-001",
        "myth_statement": MYTH.statement,
        "target_audience": "Parents and caregivers of children aged 3-12",
        "applicable_age_group": "Approximately ages 10-11",
        "evidence_assessment": {
            "category": "partially_supported",
            "summary": "Evidence is limited to specific ages and contexts.",
            "source_ids": ["PMID:9686450"],
            "limitations": ["The study concerned fifth-grade students."],
            "applicable_age_group": "Approximately ages 10-11",
            "evidence_sufficient": True,
        },
        "scientific_findings": [
            "Fixed-ability praise may affect responses to setbacks."
        ],
        "research_limitations": ["The results do not cover all ages 3-12."],
        "source_ids": ["PMID:9686450"],
        "suggested_content_angle": "Explore what praise communicates after a setback.",
        "practice_perspective": "Use curious, non-judgmental language.",
    }
    brief.update(overrides)
    return brief


def generator_for(payload: object):
    """Build a fake text generator returning one JSON payload."""
    return lambda _system, _user: json.dumps(payload)


def test_build_content_brief_returns_valid_brief_and_uses_matching_research():
    other_myth_record = research_record(
        stable_source_id="PMID:9999999",
        myth_id="M-002",
        article_title="A record for another myth",
    )
    captured: dict[str, str] = {}

    def fake_generator(system_message: str, user_message: str) -> str:
        captured["system"] = system_message
        captured["user"] = user_message
        return json.dumps(brief_data())

    brief = build_content_brief(
        MYTH,
        [research_record(), other_myth_record],
        "A curious, evidence-led psychology practice.",
        text_generator=fake_generator,
    )

    assert brief.myth_id == MYTH.id
    assert brief.source_ids == ["PMID:9686450"]
    assert "PMID:9686450" in captured["user"]
    assert "PMID:9999999" not in captured["user"]
    assert "A curious, evidence-led psychology practice." in captured["user"]
    rendered_prompt = " ".join(captured["user"].split())
    assert "does not need to cover that entire age range" in rendered_prompt
    assert (
        "Do not classify partially supported evidence as insufficient"
        in rendered_prompt
    )
    assert "Do not force specific ages into the brief" in rendered_prompt
    assert "JSON" in captured["system"]


def test_build_content_brief_stops_before_llm_without_matching_research():
    called = False

    def fake_generator(_system_message: str, _user_message: str) -> str:
        nonlocal called
        called = True
        return "{}"

    with pytest.raises(NoRelevantResearchError, match="M-001"):
        build_content_brief(
            MYTH,
            [research_record(myth_id="M-002")],
            "Brand context.",
            text_generator=fake_generator,
        )

    assert called is False


@pytest.mark.parametrize(
    "assessment_overrides",
    [
        {"category": "insufficient_evidence"},
    ],
)
def test_build_content_brief_stops_when_evidence_is_insufficient(
    assessment_overrides: dict[str, object],
):
    payload = brief_data(
        evidence_assessment={
            **brief_data()["evidence_assessment"],
            **assessment_overrides,
        }
    )

    with pytest.raises(InsufficientEvidenceError, match="insufficient"):
        build_content_brief(
            MYTH,
            [research_record()],
            "Brand context.",
            text_generator=generator_for(payload),
        )


def test_build_content_brief_derives_sufficiency_from_category():
    payload = brief_data(
        evidence_assessment={
            **brief_data()["evidence_assessment"],
            "evidence_sufficient": False,
        }
    )

    brief = build_content_brief(
        MYTH,
        [research_record()],
        "Brand context.",
        text_generator=generator_for(payload),
    )

    assert brief.evidence_assessment.category.value == "partially_supported"
    assert brief.evidence_assessment.evidence_sufficient is True


def test_build_content_brief_rejects_source_ids_not_in_research():
    payload = brief_data(source_ids=["PMID:NOT-SUPPLIED"])

    with pytest.raises(InvalidBriefResponseError, match="not supplied"):
        build_content_brief(
            MYTH,
            [research_record()],
            "Brand context.",
            text_generator=generator_for(payload),
        )


def test_build_content_brief_rejects_assessment_ids_missing_from_brief():
    assessment = {
        **brief_data()["evidence_assessment"],
        "source_ids": ["PMID:9999999"],
    }
    payload = brief_data(evidence_assessment=assessment)

    with pytest.raises(InvalidBriefResponseError, match="also appear"):
        build_content_brief(
            MYTH,
            [research_record(), research_record(stable_source_id="PMID:9999999")],
            "Brand context.",
            text_generator=generator_for(payload),
        )


def test_build_content_brief_accepts_differently_worded_age_context():
    payload = brief_data(
        applicable_age_group="Children around ages 10-11",
        evidence_assessment={
            **brief_data()["evidence_assessment"],
            "applicable_age_group": "Fifth-grade children in the cited study",
        },
    )

    brief = build_content_brief(
        MYTH,
        [research_record()],
        "Brand context.",
        text_generator=generator_for(payload),
    )

    assert brief.applicable_age_group == "Children around ages 10-11"
    assert (
        brief.evidence_assessment.applicable_age_group
        == "Fifth-grade children in the cited study"
    )


def test_build_content_brief_rejects_response_for_different_myth():
    payload = brief_data(myth_id="M-002")

    with pytest.raises(InvalidBriefResponseError, match="selected myth"):
        build_content_brief(
            MYTH,
            [research_record()],
            "Brand context.",
            text_generator=generator_for(payload),
        )


def test_build_content_brief_rejects_changed_myth_statement():
    payload = brief_data(myth_statement="A different parenting myth.")

    with pytest.raises(InvalidBriefResponseError, match="changed the selected myth"):
        build_content_brief(
            MYTH,
            [research_record()],
            "Brand context.",
            text_generator=generator_for(payload),
        )


@pytest.mark.parametrize("response", ["", "not JSON", "```json\n{}\n```"])
def test_build_content_brief_rejects_malformed_response(response: str):
    with pytest.raises(InvalidBriefResponseError, match="response"):
        build_content_brief(
            MYTH,
            [research_record()],
            "Brand context.",
            text_generator=lambda _system, _user: response,
        )


def test_build_content_brief_rejects_missing_brand_context():
    with pytest.raises(ValueError, match="brand_context"):
        build_content_brief(
            MYTH,
            [research_record()],
            " ",
            text_generator=generator_for(brief_data()),
        )
