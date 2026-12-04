"""Focused tests for the TECH-03 shared data contracts."""

from datetime import date

import pytest
from pydantic import ValidationError

from src.schemas import (
    ContentBrief,
    EvidenceAssessment,
    EvidenceStatus,
    InstagramPostDraft,
    MythDefinition,
    ResearchRecord,
)


def research_record(**overrides: object) -> dict[str, object]:
    """Return a valid research fixture with optional overrides."""
    record: dict[str, object] = {
        "stable_source_id": "PMID:9686450",
        "myth_id": "M-001",
        "article_title": "Praise and motivation",
        "authors": ["Claudia M. Mueller", "Carol S. Dweck"],
        "publication_year": 1998,
        "doi": "10.1037/0022-3514.75.1.33",
        "findings": "The study examined responses to intelligence praise.",
        "limitations": "The sample was limited to fifth-grade students.",
        "evidence_type": "Experimental research",
        "relevant_age_group": "Approximately ages 10-11",
        "retrieval_date": date(2026, 12, 4),
    }
    record.update(overrides)
    return record


def evidence_assessment(**overrides: object) -> dict[str, object]:
    """Return a valid evidence assessment fixture."""
    assessment: dict[str, object] = {
        "category": EvidenceStatus.PARTIALLY_SUPPORTED,
        "summary": "Evidence is limited to specific age groups and contexts.",
        "source_ids": ["PMID:9686450"],
        "limitations": ["The study context was not everyday parenting."],
        "applicable_age_group": "Approximately ages 10-11",
        "evidence_sufficient": True,
    }
    assessment.update(overrides)
    return assessment


def test_research_record_accepts_missing_optional_metadata() -> None:
    record = ResearchRecord(**research_record(doi=None, pmid="9686450"))

    assert record.pmid == "9686450"
    assert record.abstract_or_excerpt is None
    assert record.source_url is None


def test_research_record_requires_traceable_source() -> None:
    with pytest.raises(ValidationError, match="At least one of"):
        ResearchRecord(**research_record(doi=None))


@pytest.mark.parametrize("locator_field", ["doi", "pmid", "source_url"])
def test_research_record_rejects_whitespace_only_traceability_locator(
    locator_field: str,
) -> None:
    record = research_record(doi=None, pmid=None, source_url=None)
    record[locator_field] = " \t "

    with pytest.raises(ValidationError, match="At least one of"):
        ResearchRecord(**record)


def test_research_record_rejects_unexpected_fields() -> None:
    with pytest.raises(ValidationError):
        ResearchRecord(**research_record(unexpected_field="not allowed"))


def test_research_record_requires_relevant_age_group() -> None:
    with pytest.raises(ValidationError):
        ResearchRecord(**research_record(relevant_age_group=None))


def test_research_record_rejects_missing_required_age_group() -> None:
    record = research_record()
    record.pop("relevant_age_group")

    with pytest.raises(ValidationError, match="relevant_age_group"):
        ResearchRecord(**record)


def test_myth_definition_validates_identifier() -> None:
    myth = MythDefinition(
        id="M-001",
        category="Praise and Motivation",
        statement="Praising children for being smart makes them more motivated.",
        search_keywords=["intelligence praise"],
    )

    assert myth.id == "M-001"


def test_myth_definition_rejects_invalid_identifier() -> None:
    with pytest.raises(ValidationError):
        MythDefinition(
            id="MYTH-001",
            category="Praise and Motivation",
            statement="Praising children for being smart makes them more motivated.",
            search_keywords=["intelligence praise"],
        )


def test_evidence_assessment_rejects_invalid_status() -> None:
    with pytest.raises(ValidationError):
        EvidenceAssessment(**evidence_assessment(category="uncertain"))


def test_evidence_assessment_requires_applicable_age_group() -> None:
    with pytest.raises(ValidationError):
        EvidenceAssessment(**evidence_assessment(applicable_age_group=None))


def test_content_brief_accepts_structured_evidence() -> None:
    brief = ContentBrief(
        myth_id="M-001",
        myth_statement="Praising children for being smart makes them more motivated.",
        target_audience="Parents and caregivers of children aged 3-12",
        applicable_age_group="Approximately ages 10-11",
        evidence_assessment=EvidenceAssessment(**evidence_assessment()),
        scientific_findings=["Fixed-ability praise may affect responses to setbacks."],
        research_limitations=["Evidence does not cover all ages 3-12."],
        source_ids=["PMID:9686450"],
        suggested_content_angle="Shift from labels to specific observations.",
        practice_perspective="Use curious, non-judgmental language.",
    )

    assert brief.evidence_assessment.evidence_sufficient is True


def test_content_brief_rejects_invalid_myth_identifier() -> None:
    with pytest.raises(ValidationError):
        ContentBrief(
            myth_id="M-99",
            myth_statement="A parenting myth.",
            target_audience="Parents and caregivers of children aged 3-12",
            applicable_age_group="Approximately ages 10-11",
            evidence_assessment=EvidenceAssessment(**evidence_assessment()),
            scientific_findings=["A finding."],
            suggested_content_angle="A careful content angle.",
            practice_perspective="A non-judgmental perspective.",
        )


def test_required_text_fields_reject_empty_values() -> None:
    with pytest.raises(ValidationError):
        ContentBrief(
            myth_id="M-001",
            myth_statement="",
            target_audience="Parents and caregivers of children aged 3-12",
            applicable_age_group="Approximately ages 10-11",
            evidence_assessment=EvidenceAssessment(**evidence_assessment()),
            scientific_findings=["A finding."],
            suggested_content_angle="A careful content angle.",
            practice_perspective="A non-judgmental perspective.",
        )


def test_instagram_post_defaults_to_draft() -> None:
    post = InstagramPostDraft(
        headline="Does calling a child smart boost motivation?",
        caption="A draft caption for human review.",
        hashtags=["#Parenting"],
        source_ids=["PMID:9686450"],
    )

    assert post.status == "draft"


def test_instagram_post_requires_headline_and_caption() -> None:
    with pytest.raises(ValidationError):
        InstagramPostDraft(headline="", caption="Caption")


def test_instagram_post_rejects_non_draft_status() -> None:
    with pytest.raises(ValidationError):
        InstagramPostDraft(
            headline="Headline",
            caption="Caption",
            status="published",
        )


def test_contracts_round_trip_through_json() -> None:
    original = ResearchRecord(**research_record())
    restored = ResearchRecord.model_validate_json(original.model_dump_json())

    assert restored == original


def test_myth_definition_round_trips_through_json() -> None:
    original = MythDefinition(
        id="M-001",
        category="Praise and Motivation",
        statement="Praising children for being smart makes them more motivated.",
        search_keywords=["intelligence praise", "child motivation"],
    )
    restored = MythDefinition.model_validate_json(original.model_dump_json())

    assert restored == original


def test_evidence_assessment_round_trips_through_json() -> None:
    original = EvidenceAssessment(**evidence_assessment())
    restored = EvidenceAssessment.model_validate_json(original.model_dump_json())

    assert restored == original


def test_content_brief_round_trips_through_json() -> None:
    original = ContentBrief(
        myth_id="M-001",
        myth_statement="Praising children for being smart makes them more motivated.",
        target_audience="Parents and caregivers of children aged 3-12",
        applicable_age_group="Approximately ages 10-11",
        evidence_assessment=EvidenceAssessment(**evidence_assessment()),
        scientific_findings=[
            "Fixed-ability praise may affect responses to setbacks."
        ],
        research_limitations=["Evidence does not cover all ages 3-12."],
        source_ids=["PMID:9686450"],
        suggested_content_angle="Shift from labels to specific observations.",
        practice_perspective="Use curious, non-judgmental language.",
    )
    restored = ContentBrief.model_validate_json(original.model_dump_json())

    assert restored == original


def test_instagram_post_round_trips_through_json() -> None:
    original = InstagramPostDraft(
        headline="Does calling a child smart boost motivation?",
        caption="A draft caption for human review.",
        hashtags=["#Parenting"],
        source_ids=["PMID:9686450"],
        generated_at=None,
    )
    restored = InstagramPostDraft.model_validate_json(original.model_dump_json())

    assert restored == original
