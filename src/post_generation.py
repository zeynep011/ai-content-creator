"""Generate and validate evidence-grounded Instagram post drafts."""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from src.content_pipeline import (
    InsufficientEvidenceError,
    InvalidBriefResponseError,
    _validate_age_applicability,
    _validate_source_ids,
)
from src.llm_integration import generate_structured
from src.prompt_templates import render_prompt_template
from src.schemas import (
    ContentBrief,
    EvidenceStatus,
    InstagramPostDraft,
    ResearchRecord,
)


MAX_POST_CHARACTERS = 2_200
REQUIRED_DISCLAIMER = (
    "This content is educational and does not constitute clinical advice."
)
DEFAULT_OUTPUT_DIRECTORY = Path(__file__).resolve().parents[1] / "outputs"


class PostGenerationError(RuntimeError):
    """Raised when an Instagram draft cannot be safely generated."""


class InvalidPostResponseError(PostGenerationError):
    """Raised when the LLM response is not a valid, traceable post draft."""


TextGenerator = Callable[[str, str], str]


SYSTEM_MESSAGE = (
    "You create one evidence-grounded Instagram post draft for a child "
    "psychology practice. Use only the supplied validated brief and research "
    "records. Return exactly one JSON object with headline, caption, "
    "hashtags, and source_ids. Do not invent citations, findings, age "
    "claims, credentials, or clinical advice. Keep the status as draft."
)


def generate_instagram_post(
    brief: ContentBrief,
    research_records: Sequence[ResearchRecord],
    brand_context: str,
    *,
    user_request: str = "Create an educational Instagram post from this brief.",
    editorial_reference_status: str = "not supplied",
    editorial_reference: str = "No reference supplied.",
    output_path: str | Path | None = None,
    text_generator: TextGenerator | None = None,
) -> InstagramPostDraft:
    """Generate, validate, and save one readable Instagram post draft."""
    _validate_inputs(brief, research_records, brand_context, user_request)
    _validate_evidence_sufficiency(brief)
    _validate_brief_traceability(brief, research_records)

    research_json = json.dumps(
        [record.model_dump(mode="json") for record in research_records],
        ensure_ascii=False,
        indent=2,
    )
    user_message = render_prompt_template(
        "caption_generation.md",
        user_request=user_request.strip(),
        myth_id=brief.myth_id,
        myth_statement=brief.myth_statement,
        content_brief=brief.model_dump_json(indent=2),
        brand_context=brand_context.strip(),
        research_records=research_json,
        editorial_reference_status=editorial_reference_status.strip(),
        editorial_reference=editorial_reference.strip(),
    )

    if text_generator is None:
        post = generate_structured(
            SYSTEM_MESSAGE,
            user_message,
            InstagramPostDraft,
        )
    else:
        post = _parse_post_response(text_generator(SYSTEM_MESSAGE, user_message))
    post = _ensure_disclaimer(post)
    _validate_post(post, brief, research_records)
    _save_draft(post, brief, research_records, output_path)
    return post


def _validate_inputs(
    brief: ContentBrief,
    research_records: Sequence[ResearchRecord],
    brand_context: str,
    user_request: str,
) -> None:
    """Validate generation inputs before constructing a provider prompt."""
    if not isinstance(brief, ContentBrief):
        raise TypeError("brief must be a ContentBrief.")
    if not research_records:
        raise ValueError("research_records must not be empty.")
    if not isinstance(brand_context, str) or not brand_context.strip():
        raise ValueError("brand_context must be a non-empty string.")
    if not isinstance(user_request, str) or not user_request.strip():
        raise ValueError("user_request must be a non-empty string.")


def _validate_brief_traceability(
    brief: ContentBrief,
    research_records: Sequence[ResearchRecord],
) -> None:
    """Recheck the shared brief's evidence and age traceability at this boundary."""
    matching_records = [
        record for record in research_records if record.myth_id == brief.myth_id
    ]
    if not matching_records:
        raise InvalidPostResponseError(
            "No supplied research records match the content brief myth."
        )
    try:
        _validate_source_ids(brief, matching_records)
        _validate_age_applicability(brief, matching_records)
    except (InvalidBriefResponseError, ValueError) as error:
        raise InvalidPostResponseError(
            "The content brief is not traceable to supplied research."
        ) from error


def _validate_evidence_sufficiency(brief: ContentBrief) -> None:
    """Reject briefs that are not approved for evidence-grounded generation."""
    assessment = brief.evidence_assessment
    if (
        not assessment.evidence_sufficient
        or assessment.category == EvidenceStatus.INSUFFICIENT_EVIDENCE
    ):
        raise InsufficientEvidenceError(
            f"Evidence is insufficient to generate a post for myth {brief.myth_id}."
        )


def _parse_post_response(response: str) -> InstagramPostDraft:
    """Parse the provider's JSON response into the shared draft contract."""
    if not isinstance(response, str) or not response.strip():
        raise InvalidPostResponseError("The LLM returned an empty post response.")
    try:
        parsed: Any = json.loads(response)
        return InstagramPostDraft.model_validate(parsed)
    except (json.JSONDecodeError, ValidationError, TypeError) as error:
        raise InvalidPostResponseError(
            "The LLM response is not valid JSON for an InstagramPostDraft."
        ) from error


def _ensure_disclaimer(post: InstagramPostDraft) -> InstagramPostDraft:
    """Append the required disclaimer when the provider omitted it."""
    if REQUIRED_DISCLAIMER in post.caption:
        return post
    return post.model_copy(
        update={"caption": f"{post.caption.rstrip()}\n\n{REQUIRED_DISCLAIMER}"}
    )


def _validate_post(
    post: InstagramPostDraft,
    brief: ContentBrief,
    research_records: Sequence[ResearchRecord],
) -> None:
    """Enforce FR-10 content, citation, safety, and formatting rules."""
    if post.status != "draft":
        raise InvalidPostResponseError("Generated Instagram posts must remain drafts.")
    if REQUIRED_DISCLAIMER not in post.caption:
        raise InvalidPostResponseError("The required clinical disclaimer is missing.")
    if not 3 <= len(post.hashtags) <= 5:
        raise InvalidPostResponseError("The draft must contain three to five hashtags.")
    if any(not hashtag.startswith("#") or len(hashtag) == 1 for hashtag in post.hashtags):
        raise InvalidPostResponseError("Each hashtag must be a non-empty hashtag.")

    valid_source_ids = {
        record.stable_source_id
        for record in research_records
        if record.myth_id == brief.myth_id
    }
    cited_source_ids = set(post.source_ids)
    if not cited_source_ids:
        raise InvalidPostResponseError("The draft must include citation IDs.")
    if not cited_source_ids.issubset(valid_source_ids):
        raise InvalidPostResponseError(
            "The draft cites source IDs that were not supplied for the selected myth."
        )
    if not cited_source_ids.issubset(set(brief.source_ids)):
        raise InvalidPostResponseError(
            "The draft cites source IDs that are absent from the validated brief."
        )
    if len(post.source_ids) != len(cited_source_ids):
        raise InvalidPostResponseError("The draft contains duplicate citation IDs.")

    publishable_text = _format_publishable_text(post)
    if len(publishable_text) > MAX_POST_CHARACTERS:
        raise InvalidPostResponseError(
            "The complete post is longer than 2,200 characters."
        )


def _format_publishable_text(post: InstagramPostDraft) -> str:
    """Return publishable content, excluding internal traceability metadata."""
    return "\n\n".join(
        (
            post.headline.strip(),
            post.caption.strip(),
            " ".join(post.hashtags),
        )
    )


def _format_draft(post: InstagramPostDraft) -> str:
    """Return the readable draft representation including internal source IDs."""
    return "\n\n".join(
        (_format_publishable_text(post), "Sources: " + ", ".join(post.source_ids))
    )


def _save_draft(
    post: InstagramPostDraft,
    brief: ContentBrief,
    research_records: Sequence[ResearchRecord],
    output_path: str | Path | None,
) -> Path:
    """Save a readable draft and return its path."""
    destination = Path(output_path) if output_path else (
        DEFAULT_OUTPUT_DIRECTORY / f"instagram_draft_{brief.myth_id}.txt"
    )
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            "Status: draft\n"
            f"Generated at: {datetime.now(timezone.utc).isoformat()}\n\n"
            + _format_draft(post)
            + "\n\nScientific references:\n"
            + _format_references(post, research_records)
            + "\n",
            encoding="utf-8",
        )
    except OSError as error:
        raise PostGenerationError(
            f"Could not save the Instagram draft to {destination}."
        ) from error
    return destination


def _format_references(
    post: InstagramPostDraft,
    research_records: Sequence[ResearchRecord],
) -> str:
    """Return readable metadata for the draft's validated scientific sources."""
    records_by_id = {
        record.stable_source_id: record for record in research_records
    }
    references = []
    for source_id in post.source_ids:
        record = records_by_id[source_id]
        locator = record.doi or record.pmid or record.source_url or "no locator"
        references.append(
            f"- {record.stable_source_id}: {record.article_title} "
            f"({record.publication_year or 'n.d.'}); {locator}"
        )
    return "\n".join(references)
