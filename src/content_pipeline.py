"""Brief generation for the content-generation pipeline."""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence

from pydantic import ValidationError

from src.llm_integration import generate_structured
from src.prompt_templates import render_prompt_template
from src.schemas import ContentBrief, EvidenceStatus, MythDefinition, ResearchRecord


class BriefGenerationError(RuntimeError):
    """Raised when a content brief cannot be generated safely."""


class NoRelevantResearchError(BriefGenerationError):
    """Raised when no research records match the requested myth."""


class InsufficientEvidenceError(BriefGenerationError):
    """Raised when the assessment says the supplied evidence is insufficient."""


class InvalidBriefResponseError(BriefGenerationError):
    """Raised when the LLM response is not a traceable, valid content brief."""


SYSTEM_MESSAGE = (
    "You prepare evidence-grounded content briefs for a child psychology "
    "practice. Use only the supplied research records and brand context. "
    "Do not invent findings, sources, credentials, or age applicability. "
    "Return one JSON object matching the requested schema, without Markdown."
)

TextGenerator = Callable[[str, str], str]


def build_content_brief(
    myth: MythDefinition,
    research_records: Sequence[ResearchRecord],
    brand_context: str,
    *,
    text_generator: TextGenerator | None = None,
) -> ContentBrief:
    """Generate a validated, source-traceable brief for one predefined myth.

    Research records for other myths are excluded before prompt construction.
    The generated source IDs and age group are then checked against the
    selected myth's supplied records. Insufficient evidence stops the stage.
    """
    matching_records = [
        record for record in research_records if record.myth_id == myth.id
    ]
    if not matching_records:
        raise NoRelevantResearchError(
            f"No research records are available for myth {myth.id}."
        )
    if not isinstance(brand_context, str) or not brand_context.strip():
        raise ValueError("brand_context must be a non-empty string.")

    source_ids = [record.stable_source_id for record in matching_records]
    if len(source_ids) != len(set(source_ids)):
        raise BriefGenerationError(
            f"Duplicate research source IDs were supplied for myth {myth.id}."
        )

    research_json = json.dumps(
        [record.model_dump(mode="json") for record in matching_records],
        ensure_ascii=False,
        indent=2,
    )
    user_message = render_prompt_template(
        "content_brief.md",
        myth_id=myth.id,
        myth_statement=myth.statement,
        target_audience="Parents and caregivers of children aged 3-12",
        research_records=research_json,
        brand_context=brand_context.strip(),
    )

    if text_generator is None:
        brief = generate_structured(
            SYSTEM_MESSAGE,
            user_message,
            ContentBrief,
        )
    else:
        brief = _parse_content_brief(text_generator(SYSTEM_MESSAGE, user_message))
    if brief.myth_id != myth.id:
        raise InvalidBriefResponseError(
            "The generated brief does not match the selected myth."
        )
    if brief.myth_statement.strip() != myth.statement.strip():
        raise InvalidBriefResponseError(
            "The generated brief changed the selected myth statement."
        )

    if (
        not brief.evidence_assessment.evidence_sufficient
        or brief.evidence_assessment.category is EvidenceStatus.INSUFFICIENT_EVIDENCE
    ):
        raise InsufficientEvidenceError(
            f"Evidence is insufficient to generate a brief for myth {myth.id}."
        )

    _validate_source_ids(brief, matching_records)
    _validate_age_applicability(brief, matching_records)
    return brief


def _parse_content_brief(response: str) -> ContentBrief:
    """Parse a provider response into the shared content brief contract."""
    if not isinstance(response, str) or not response.strip():
        raise InvalidBriefResponseError(
            "The LLM returned an empty content brief response."
        )
    try:
        parsed = json.loads(response)
        return ContentBrief.model_validate(parsed)
    except (json.JSONDecodeError, ValidationError, TypeError) as error:
        raise InvalidBriefResponseError(
            "The LLM response is not valid JSON for the ContentBrief schema."
        ) from error


def _validate_source_ids(
    brief: ContentBrief,
    research_records: Sequence[ResearchRecord],
) -> None:
    """Require the brief and assessment to cite only supplied research."""
    brief_source_ids = brief.source_ids
    assessment_source_ids = brief.evidence_assessment.source_ids
    if not brief_source_ids or not assessment_source_ids:
        raise InvalidBriefResponseError(
            "The brief and evidence assessment must include source IDs."
        )
    if (
        len(brief_source_ids) != len(set(brief_source_ids))
        or len(assessment_source_ids) != len(set(assessment_source_ids))
    ):
        raise InvalidBriefResponseError(
            "The brief contains duplicate source IDs."
        )

    valid_source_ids = {record.stable_source_id for record in research_records}
    cited_source_ids = set(brief_source_ids) | set(assessment_source_ids)
    unknown_source_ids = cited_source_ids - valid_source_ids
    if unknown_source_ids:
        raise InvalidBriefResponseError(
            "The brief cites source IDs that were not supplied for the selected myth."
        )
    if not set(assessment_source_ids).issubset(brief_source_ids):
        raise InvalidBriefResponseError(
            "Evidence assessment source IDs must also appear in the brief."
        )


def _validate_age_applicability(
    brief: ContentBrief,
    research_records: Sequence[ResearchRecord],
) -> None:
    """Ensure the brief's stated age group is explicitly supported by a cited record."""
    normalized_brief_age = " ".join(brief.applicable_age_group.split()).casefold()
    normalized_assessment_age = " ".join(
        brief.evidence_assessment.applicable_age_group.split()
    ).casefold()
    if normalized_brief_age != normalized_assessment_age:
        raise InvalidBriefResponseError(
            "The brief and evidence assessment must use the same applicable age group."
        )

    cited_ids = set(brief.source_ids)
    supported_age_groups = {
        " ".join(record.relevant_age_group.split()).casefold()
        for record in research_records
        if record.stable_source_id in cited_ids
    }
    if normalized_brief_age not in supported_age_groups:
        raise InvalidBriefResponseError(
            "The applicable age group must match an age group in a cited research record."
        )
