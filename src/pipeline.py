"""Orchestrate the evidence-aware content creation stages."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from src.content_pipeline import TextGenerator, build_content_brief
from src.post_generation import (
    DEFAULT_OUTPUT_DIRECTORY,
    generate_instagram_post,
)
from src.schemas import (
    ContentBrief,
    InstagramPostDraft,
    MythDefinition,
    ResearchRecord,
)


@dataclass(frozen=True)
class PipelineResult:
    """Validated brief and saved draft produced by the core pipeline."""

    brief: ContentBrief
    post: InstagramPostDraft
    output_path: Path


def run_content_pipeline(
    myth: MythDefinition,
    research_records: Sequence[ResearchRecord],
    brand_context: str,
    *,
    user_request: str = "Create an educational Instagram post from this brief.",
    editorial_reference_status: str = "not supplied",
    editorial_reference: str = "No reference supplied.",
    output_path: str | Path | None = None,
    text_generator: TextGenerator | None = None,
) -> PipelineResult:
    """Build an evidence-validated brief, then generate and save its post.

    Brief generation raises when evidence is missing or insufficient, so the
    post-generation model call and draft write happen only after that gate.
    """
    brief = build_content_brief(
        myth,
        research_records,
        brand_context,
        text_generator=text_generator,
    )
    post = generate_instagram_post(
        brief,
        research_records,
        brand_context,
        user_request=user_request,
        editorial_reference_status=editorial_reference_status,
        editorial_reference=editorial_reference,
        output_path=output_path,
        text_generator=text_generator,
    )
    saved_path = Path(output_path) if output_path else (
        DEFAULT_OUTPUT_DIRECTORY / f"instagram_draft_{myth.id}.txt"
    )
    return PipelineResult(brief=brief, post=post, output_path=saved_path)


def load_approved_research_records(
    records: Sequence[dict[str, object]],
) -> list[ResearchRecord]:
    """Convert curated Markdown entries, excluding review-pending records."""
    approved: list[ResearchRecord] = []
    for record in records:
        status = str(record.get("curation_status", "")).strip().casefold()
        if status and status not in {"approved", "curated"}:
            continue

        authors = _split_values(record.get("authors"))
        publication_year = _optional_integer(record.get("publication_year"))
        approved.append(
            ResearchRecord.model_validate(
                {
                    "stable_source_id": record.get("source_id"),
                    "myth_id": record.get("myth_id"),
                    "article_title": record.get("title"),
                    "authors": authors,
                    "publication_year": publication_year,
                    "doi": _optional_locator(record.get("doi")),
                    "pmid": _optional_locator(record.get("pmid")),
                    "source_url": _optional_locator(record.get("source_url")),
                    "abstract_or_excerpt": _optional_locator(
                        record.get("abstract_or_excerpt")
                    ),
                    "findings": record.get("research_findings"),
                    "limitations": _optional_locator(
                        record.get("research_limitations")
                    ),
                    "evidence_type": _optional_locator(record.get("evidence_type")),
                    "relevant_age_group": record.get("relevant_age_group"),
                    "retrieval_date": _optional_locator(record.get("retrieval_date")),
                }
            )
        )
    return approved


def _split_values(value: object) -> list[str]:
    if not isinstance(value, str) or not value.strip():
        return []
    return [item.strip() for item in value.split(";") if item.strip()]


def _optional_integer(value: object) -> int | None:
    try:
        return int(str(value).strip()) if value is not None else None
    except ValueError:
        return None


def _optional_locator(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    normalized = value.strip()
    if not normalized or normalized.casefold() in {
        "not provided by europe pmc.",
        "pending human review.",
        "not yet assessed.",
    }:
        return None
    return normalized
