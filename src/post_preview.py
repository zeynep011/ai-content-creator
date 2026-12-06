"""Render a saved Instagram draft as an isolated browser preview."""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any

from src.knowledge_base import load_research_records


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PREVIEW_TEMPLATE = PROJECT_ROOT / "templates" / "post_preview.html"
DEFAULT_RESEARCH_DOCUMENT = (
    PROJECT_ROOT / "knowledge_base" / "secondary" / "research.md"
)


class PreviewGenerationError(RuntimeError):
    """Raised when a saved draft cannot be rendered as a preview."""


def create_post_preview(
    draft_path: str | Path,
    *,
    output_path: str | Path | None = None,
    template_path: str | Path = DEFAULT_PREVIEW_TEMPLATE,
    research_document: str | Path = DEFAULT_RESEARCH_DOCUMENT,
) -> Path:
    """Create a local HTML preview from an existing readable draft file.

    The preview is presentation-only. It does not call the LLM, alter the
    draft, publish content, or change any pipeline state.
    """
    draft = Path(draft_path)
    try:
        draft_text = draft.read_text(encoding="utf-8")
        template = Path(template_path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise PreviewGenerationError(
            f"Could not read the draft or preview template: {error}"
        ) from error

    headline, caption, hashtags, source_ids = _parse_draft(draft_text)
    review_records = _load_review_records(research_document)
    rendered = template
    replacements = {
        "{{headline}}": html.escape(headline),
        "{{caption}}": _format_caption(caption),
        "{{hashtags}}": html.escape(" ".join(hashtags)),
        "{{review_references}}": _format_review_references(
            source_ids, review_records
        ),
    }
    for marker, value in replacements.items():
        rendered = rendered.replace(marker, value)

    destination = Path(output_path) if output_path else draft.with_name(
        f"{draft.stem}_preview.html"
    )
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered, encoding="utf-8")
    except OSError as error:
        raise PreviewGenerationError(
            f"Could not save the post preview to {destination}."
        ) from error
    return destination


def _parse_draft(draft_text: str) -> tuple[str, str, list[str], list[str]]:
    """Extract publishable fields from the existing readable draft format."""
    if not isinstance(draft_text, str) or not draft_text.strip():
        raise PreviewGenerationError("The saved draft is empty.")

    content, source_section = _split_source_section(draft_text)
    content_lines = content.splitlines()
    try:
        content_start = next(
            index
            for index, line in enumerate(content_lines)
            if line.strip() and not line.startswith("Status:")
            and not line.startswith("Generated at:")
        )
    except StopIteration as error:
        raise PreviewGenerationError("The saved draft has no publishable content.") from error

    publishable = "\n".join(content_lines[content_start:]).strip()
    sections = [section.strip() for section in publishable.split("\n\n") if section.strip()]
    if len(sections) < 3:
        raise PreviewGenerationError(
            "The saved draft does not contain a headline, caption, and hashtags."
        )
    hashtags = sections[-1].split()
    if not hashtags or any(not tag.startswith("#") for tag in hashtags):
        raise PreviewGenerationError("The saved draft contains invalid hashtags.")
    source_ids = _parse_source_ids(source_section)
    return sections[0], "\n\n".join(sections[1:-1]), hashtags, source_ids


def _split_source_section(draft_text: str) -> tuple[str, str]:
    """Separate publishable content from the draft's internal references."""
    marker = "\n\nSources:"
    if marker not in draft_text:
        return draft_text, ""
    return draft_text.split(marker, 1)


def _parse_source_ids(source_section: str) -> list[str]:
    """Read source IDs from the existing ``Sources:`` draft line."""
    first_line, _, _ = source_section.partition("\n\nScientific references:")
    source_text = first_line.removeprefix("Sources:").strip()
    return [source_id.strip() for source_id in source_text.split(",") if source_id.strip()]


def _load_review_records(research_document: str | Path) -> list[dict[str, Any]]:
    """Load research metadata without making preview generation a hard gate."""
    try:
        return load_research_records(research_document)
    except Exception:
        return []


def _format_review_references(
    source_ids: list[str], records: list[dict[str, Any]]
) -> str:
    """Render traceability metadata and evidence limits for human reviewers."""
    records_by_id = {
        str(record.get("source_id")): record for record in records
    }
    if not source_ids:
        return (
            '<p class="review-empty">No source IDs were found in the saved draft. '
            "Human review is required.</p>"
        )

    items: list[str] = []
    for source_id in source_ids:
        record = records_by_id.get(source_id)
        if record is None:
            items.append(
                f"<li><strong>{html.escape(source_id)}</strong> — "
                "Research metadata was not found in the curated knowledge base.</li>"
            )
            continue
        title = html.escape(str(record.get("title", "Untitled article")))
        authors = html.escape(str(record.get("authors", "Authors not recorded")))
        year = html.escape(str(record.get("publication_year", "n.d.")))
        age_group = html.escape(
            str(record.get("relevant_age_group", "Age applicability not recorded"))
        )
        limitations = html.escape(
            str(record.get("research_limitations", "Limitations not recorded"))
        )
        locator = _format_locator(record)
        items.append(
            "<li>"
            f"<strong>{title}</strong> ({year})<br>"
            f"<span>Source: {html.escape(source_id)}; Authors: {authors}</span><br>"
            f"<span>Locator: {locator}</span><br>"
            f"<span>Relevant age group: {age_group}</span><br>"
            f"<span>Limitations: {limitations}</span>"
            "</li>"
        )
    return "<ul>" + "".join(items) + "</ul>"


def _format_locator(record: dict[str, Any]) -> str:
    """Return the first available traceable locator for a research record."""
    for field in ("doi", "pmid", "source_url"):
        value = record.get(field)
        if value:
            return html.escape(str(value))
    return "Not recorded"


def _format_caption(caption: str) -> str:
    """Escape caption text while preserving paragraph breaks in HTML."""
    paragraphs = [html.escape(part.strip()) for part in caption.split("\n\n")]
    return "<br><br>".join(paragraphs)
