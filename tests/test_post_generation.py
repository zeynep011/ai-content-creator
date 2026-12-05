"""Focused FR-10 tests for Instagram post generation."""

import json

import pytest

from src.content_pipeline import InsufficientEvidenceError
from src.post_generation import (
    REQUIRED_DISCLAIMER,
    InvalidPostResponseError,
    generate_instagram_post,
)
from src.schemas import ContentBrief, ResearchRecord


def research_record() -> ResearchRecord:
    """Return the curated M-001 research fixture."""
    return ResearchRecord(
        stable_source_id="PMID:9686450",
        myth_id="M-001",
        article_title="Praise for intelligence can undermine motivation",
        authors=["Claudia M. Mueller", "Carol S. Dweck"],
        publication_year=1998,
        doi="10.1037/0022-3517.75.1.33",
        pmid="9686450",
        findings="Fixed-ability praise affected responses to setbacks.",
        limitations="The comparison concerned fifth-grade students.",
        evidence_type="Experimental research",
        relevant_age_group="Approximately ages 10-11",
    )


def content_brief(
    *,
    applicable_age_group: str = "Approximately ages 10-11",
    assessment_age_group: str | None = None,
) -> ContentBrief:
    """Return a traceable validated brief fixture."""
    if assessment_age_group is None:
        assessment_age_group = applicable_age_group
    return ContentBrief(
        myth_id="M-001",
        myth_statement="Praising children for being smart makes them more motivated.",
        target_audience="Parents and caregivers of children aged 3-12",
        applicable_age_group=applicable_age_group,
        evidence_assessment={
            "category": "partially_supported",
            "summary": "Evidence is limited to specific ages and contexts.",
            "source_ids": ["PMID:9686450"],
            "limitations": ["The study concerned fifth-grade students."],
            "applicable_age_group": assessment_age_group,
            "evidence_sufficient": True,
        },
        scientific_findings=["Fixed-ability praise may affect responses to setbacks."],
        research_limitations=["The results do not cover all ages 3-12."],
        source_ids=["PMID:9686450"],
        suggested_content_angle="Explore what praise communicates after a setback.",
        practice_perspective="Use curious, non-judgmental language.",
    )


def post_data(**overrides: object) -> dict[str, object]:
    """Return a valid provider response with optional overrides."""
    data: dict[str, object] = {
        "headline": "Does calling a child smart always help?",
        "caption": (
            "When a child struggles, praise can shape what they think success means. "
            "One study of fifth-grade students found that intelligence praise could "
            "affect responses to setbacks. The evidence is limited to approximately "
            "ages 10-11, so it does not support claims about every child aged 3-12. "
            "Try praising effort, strategies, or persistence without turning it into "
            "a formula. PMID:9686450\n\n"
            f"{REQUIRED_DISCLAIMER}"
        ),
        "hashtags": ["#ParentingResearch", "#ChildPsychology", "#MindfulParenting"],
        "source_ids": ["PMID:9686450"],
    }
    data.update(overrides)
    return data


def generator_for(payload: object):
    """Build a fake text generator returning one JSON payload."""
    return lambda _system, _user: json.dumps(payload)


def test_generates_valid_post_and_saves_readable_draft(tmp_path):
    output_path = tmp_path / "instagram-draft.txt"
    post = generate_instagram_post(
        content_brief(),
        [research_record()],
        "A curious, evidence-led psychology practice.",
        output_path=output_path,
        text_generator=generator_for(post_data()),
    )

    assert post.status == "draft"
    assert output_path.exists()
    saved = output_path.read_text(encoding="utf-8")
    assert post.headline in saved
    assert REQUIRED_DISCLAIMER in saved
    assert "PMID:9686450" in saved
    assert "Praise for intelligence can undermine motivation" in saved


def test_generates_post_with_differently_worded_age_context(tmp_path):
    post = generate_instagram_post(
        content_brief(
            applicable_age_group="Children around ages 10-11",
            assessment_age_group="Fifth-grade children in the cited study",
        ),
        [research_record()],
        "Brand context.",
        output_path=tmp_path / "draft.txt",
        text_generator=generator_for(post_data()),
    )

    assert post.status == "draft"


@pytest.mark.parametrize(
    "overrides, message",
    [
        ({"source_ids": ["PMID:NOT-SUPPLIED"]}, "not supplied"),
        ({"hashtags": ["#One", "#Two"]}, "three to five"),
    ],
)
def test_rejects_invalid_post_requirements(tmp_path, overrides, message):
    with pytest.raises(InvalidPostResponseError, match=message):
        generate_instagram_post(
            content_brief(),
            [research_record()],
            "Brand context.",
            output_path=tmp_path / "draft.txt",
            text_generator=generator_for(post_data(**overrides)),
        )


def test_rejects_malformed_hashtag_format(tmp_path):
    with pytest.raises(InvalidPostResponseError, match="non-empty hashtag"):
        generate_instagram_post(
            content_brief(),
            [research_record()],
            "Brand context.",
            output_path=tmp_path / "draft.txt",
            text_generator=generator_for(
                post_data(
                    hashtags=["ParentingResearch", "#ChildPsychology", "#MindfulParenting"]
                )
            ),
        )


def test_rejects_duplicate_citation_ids(tmp_path):
    with pytest.raises(InvalidPostResponseError, match="duplicate citation"):
        generate_instagram_post(
            content_brief(),
            [research_record()],
            "Brand context.",
            output_path=tmp_path / "draft.txt",
            text_generator=generator_for(
                post_data(source_ids=["PMID:9686450", "PMID:9686450"])
            ),
        )


def test_rejects_citation_id_absent_from_validated_brief(tmp_path):
    additional_record = research_record().model_copy(
        update={"stable_source_id": "PMID:9999999", "pmid": "9999999"}
    )
    with pytest.raises(InvalidPostResponseError, match="absent from the validated brief"):
        generate_instagram_post(
            content_brief(),
            [research_record(), additional_record],
            "Brand context.",
            output_path=tmp_path / "draft.txt",
            text_generator=generator_for(post_data(source_ids=["PMID:9999999"])),
        )


def test_rejects_post_over_2200_characters(tmp_path):
    long_caption = "x" * 2_200 + "\n\n" + REQUIRED_DISCLAIMER
    with pytest.raises(InvalidPostResponseError, match="2,200"):
        generate_instagram_post(
            content_brief(),
            [research_record()],
            "Brand context.",
            output_path=tmp_path / "draft.txt",
            text_generator=generator_for(post_data(caption=long_caption)),
        )


def test_excludes_internal_source_ids_and_reference_metadata_from_length(
    tmp_path,
):
    record = research_record().model_copy(
        update={"article_title": "A very long reference title " * 200}
    )
    post = generate_instagram_post(
        content_brief(),
        [record],
        "Brand context.",
        output_path=tmp_path / "draft.txt",
        text_generator=generator_for(post_data()),
    )

    assert post.status == "draft"
    saved = (tmp_path / "draft.txt").read_text(encoding="utf-8")
    assert "A very long reference title" in saved


def test_spaces_and_line_breaks_count_toward_publishable_limit(tmp_path):
    caption = "x" * 2_100 + "\n\n" + REQUIRED_DISCLAIMER
    with pytest.raises(InvalidPostResponseError, match="2,200"):
        generate_instagram_post(
            content_brief(),
            [research_record()],
            "Brand context.",
            output_path=tmp_path / "draft.txt",
            text_generator=generator_for(post_data(caption=caption)),
        )


def test_appends_required_disclaimer_when_provider_omits_it(tmp_path):
    post = generate_instagram_post(
        content_brief(),
        [research_record()],
        "Brand context.",
        output_path=tmp_path / "draft.txt",
        text_generator=generator_for(
            post_data(caption="A short evidence-grounded caption.")
        ),
    )

    assert post.caption.endswith(REQUIRED_DISCLAIMER)


def test_rejects_malformed_provider_response(tmp_path):
    with pytest.raises(InvalidPostResponseError, match="valid JSON"):
        generate_instagram_post(
            content_brief(),
            [research_record()],
            "Brand context.",
            output_path=tmp_path / "draft.txt",
            text_generator=lambda _system, _user: "not JSON",
        )


def test_does_not_save_when_provider_output_is_invalid(tmp_path):
    output_path = tmp_path / "draft.txt"
    with pytest.raises(InvalidPostResponseError):
        generate_instagram_post(
            content_brief(),
            [research_record()],
            "Brand context.",
            output_path=output_path,
            text_generator=generator_for(post_data(source_ids=["PMID:bad"])),
        )
    assert not output_path.exists()


@pytest.mark.parametrize(
    "assessment_updates",
    [
        {"category": "insufficient_evidence"},
    ],
)
def test_rejects_insufficient_brief_before_calling_provider(
    tmp_path, assessment_updates
):
    brief = content_brief().model_copy(
        update={
            "evidence_assessment": content_brief().evidence_assessment.model_copy(
                update=assessment_updates
            )
        }
    )
    provider_called = False

    def unexpected_provider_call(_system, _user):
        nonlocal provider_called
        provider_called = True
        return json.dumps(post_data())

    with pytest.raises(InsufficientEvidenceError, match="Evidence is insufficient"):
        generate_instagram_post(
            brief,
            [research_record()],
            "Brand context.",
            output_path=tmp_path / "draft.txt",
            text_generator=unexpected_provider_call,
        )

    assert not provider_called
    assert not (tmp_path / "draft.txt").exists()


def test_allows_partially_supported_brief_and_normalizes_sufficiency(tmp_path):
    brief = content_brief().model_copy(
        update={
            "evidence_assessment": content_brief().evidence_assessment.model_copy(
                update={"evidence_sufficient": False}
            )
        }
    )
    captured: dict[str, str] = {}

    def diagnostic_provider(_system: str, user: str) -> str:
        captured["user"] = user
        return json.dumps(post_data())

    post = generate_instagram_post(
        brief,
        [research_record()],
        "Brand context.",
        output_path=tmp_path / "draft.txt",
        text_generator=diagnostic_provider,
    )

    assert post.status == "draft"
    assert '"evidence_sufficient": true' in captured["user"]
