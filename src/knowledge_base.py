"""Persist curated scientific evidence in the secondary knowledge base."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Iterable, Mapping


class ResearchKnowledgeBaseError(Exception):
    """Raised when a research document cannot be read or updated safely."""


_RECORD_PATTERN = re.compile(
    r"(?ms)^### ([^\r\n]+)\r?\n(.*?)(?=^#{2,3}\s|\Z)"
)
_FIELD_PATTERN = re.compile(r"(?m)^- \*\*([^*]+):\*\*\s*(.*)$")
_FIELD_LABELS = {
    "source_id": "Stable source ID",
    "myth_id": "Parenting myth ID",
    "title": "Article title",
    "authors": "Authors",
    "publication_year": "Publication year",
    "doi": "DOI",
    "pmid": "PMID",
    "source_url": "Source URL",
    "abstract_or_excerpt": "Available abstract or authorised excerpt",
    "research_findings": "Findings",
    "research_limitations": "Limitations",
    "evidence_type": "Evidence type",
    "relevant_age_group": "Relevant age group",
    "retrieval_date": "Retrieval date",
    "curation_status": "Curation status",
    "provider": "Provider",
    "related_myth_ids": "Related myth IDs",
}
_LABEL_FIELDS = {label: field for field, label in _FIELD_LABELS.items()}
_FIELD_ORDER = tuple(_FIELD_LABELS)
_CURATED_FIELDS = {
    "research_findings",
    "research_limitations",
    "evidence_type",
    "relevant_age_group",
    "curation_status",
}
_MISSING_PROVIDER_VALUE = "Not provided by Europe PMC."


def load_research_records(path: str | Path) -> list[dict[str, Any]]:
    """Load evidence records from the Markdown format used by research.md."""
    research_path = Path(path)
    try:
        content = research_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise ResearchKnowledgeBaseError(
            f"Could not read research document {research_path}: {error}"
        ) from error
    return _parse_research_records(content, research_path)


def upsert_research_records(
    path: str | Path,
    new_records: Iterable[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    """Insert or refresh records without replacing curated evidence notes.

    Records are matched by stable ``source_id``. Empty incoming values do not
    erase existing values, and human-curated notes are never replaced by API
    metadata. Only the research document is written; myth configuration lives
    in its own JSON file and is never opened for writing.
    """
    research_path = Path(path)
    try:
        content = research_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise ResearchKnowledgeBaseError(
            f"Could not read research document {research_path}: {error}"
        ) from error

    existing_records = _parse_research_records(content, research_path)
    merged_by_id = {record["source_id"]: record for record in existing_records}
    new_source_ids: list[str] = []

    for incoming_record in new_records:
        incoming = dict(incoming_record)
        source_id = incoming.get("source_id")
        myth_id = incoming.get("myth_id")
        title = incoming.get("title")
        if not isinstance(source_id, str) or not source_id.strip():
            raise ResearchKnowledgeBaseError(
                "A research record requires a non-empty stable source_id."
            )
        if not isinstance(myth_id, str) or not myth_id.strip():
            raise ResearchKnowledgeBaseError(
                f"Research record {source_id} requires a myth_id."
            )
        if not isinstance(title, str) or not title.strip():
            raise ResearchKnowledgeBaseError(
                f"Research record {source_id} requires a title."
            )

        existing = merged_by_id.get(source_id)
        if existing is None:
            incoming.setdefault("curation_status", "Needs review")
            incoming.setdefault("research_findings", "Pending human review.")
            incoming.setdefault("research_limitations", "Pending human review.")
            incoming.setdefault("evidence_type", "Not yet assessed.")
            incoming.setdefault("relevant_age_group", "Not yet assessed.")
            for field in (
                "authors",
                "publication_year",
                "doi",
                "pmid",
                "abstract_or_excerpt",
            ):
                if not incoming.get(field):
                    incoming[field] = _MISSING_PROVIDER_VALUE
            if source_id not in new_source_ids:
                new_source_ids.append(source_id)
            merged_by_id[source_id] = incoming
            continue

        merged = dict(existing)
        previous_myth_id = merged.get("myth_id")
        for key, value in incoming.items():
            if key in _CURATED_FIELDS:
                continue
            if value is None or value == "" or value == []:
                continue
            if key == "myth_id" and value != previous_myth_id:
                related_ids = set(merged.get("related_myth_ids", []))
                related_ids.update((str(previous_myth_id), str(value)))
                merged["related_myth_ids"] = sorted(related_ids)
                continue
            merged[key] = value
        merged_by_id[source_id] = merged

    updated_content = _replace_existing_records(content, merged_by_id)
    if new_source_ids:
        additions = [
            _render_record(merged_by_id[source_id]) for source_id in new_source_ids
        ]
        updated_content = _append_new_records(updated_content, additions)

    try:
        research_path.write_text(updated_content, encoding="utf-8")
    except OSError as error:
        raise ResearchKnowledgeBaseError(
            f"Could not write research document {research_path}: {error}"
        ) from error
    return sorted(merged_by_id.values(), key=lambda item: item["source_id"])


def _parse_research_records(
    content: str, path: Path
) -> list[dict[str, Any]]:
    """Parse metadata bullets while retaining unknown source fields."""
    records: list[dict[str, Any]] = []
    seen_source_ids: set[str] = set()
    for match in _RECORD_PATTERN.finditer(content):
        record: dict[str, Any] = {}
        for field_match in _FIELD_PATTERN.finditer(match.group(2)):
            label = field_match.group(1).strip()
            value = field_match.group(2).strip()
            key = _LABEL_FIELDS.get(label, label)
            record[key] = value

        source_id = record.get("source_id")
        if source_id is None:
            continue
        if not isinstance(source_id, str) or not source_id.strip():
            raise ResearchKnowledgeBaseError(
                f"Research record in {path} has an empty stable source ID."
            )
        if source_id in seen_source_ids:
            raise ResearchKnowledgeBaseError(
                f"Duplicate research source ID in {path}: {source_id}"
            )
        seen_source_ids.add(source_id)
        records.append(record)
    return records


def _replace_existing_records(
    content: str, records_by_id: Mapping[str, Mapping[str, Any]]
) -> str:
    """Replace only records present in the document, preserving surrounding text."""
    replacements: list[tuple[int, int, str]] = []
    for match in _RECORD_PATTERN.finditer(content):
        parsed = _parse_record_body(match.group(2))
        source_id = parsed.get("source_id")
        if source_id in records_by_id:
            replacements.append(
                (match.start(), match.end(), _render_record(records_by_id[source_id]))
            )

    for start, end, replacement in reversed(replacements):
        content = content[:start] + replacement + content[end:]
    return content


def _parse_record_body(body: str) -> dict[str, str]:
    """Parse one record body into normalized fields for ID matching."""
    record = {}
    for field_match in _FIELD_PATTERN.finditer(body):
        label = field_match.group(1).strip()
        record[_LABEL_FIELDS.get(label, label)] = field_match.group(2).strip()
    return record


def _render_record(record: Mapping[str, Any]) -> str:
    """Render one evidence record in the repository's established Markdown form."""
    source_id = str(record["source_id"])
    heading_id = source_id.replace(":", ": ", 1) if ":" in source_id else source_id
    lines = [f"### {heading_id} — {record['title']}", ""]
    for field in _FIELD_ORDER:
        value = record.get(field)
        if value is None or value == "":
            continue
        if isinstance(value, list):
            value = "; ".join(str(item) for item in value)
        value = " ".join(str(value).splitlines()).strip()
        lines.append(f"- **{_FIELD_LABELS[field]}:** {value}")

    extra_fields = sorted(
        key for key in record if key not in _FIELD_LABELS
    )
    for field in extra_fields:
        value = record[field]
        if isinstance(value, list):
            value = "; ".join(str(item) for item in value)
        value = " ".join(str(value).splitlines()).strip()
        lines.append(f"- **{field}:** {value}")
    return "\n".join(lines) + "\n"


def _append_new_records(content: str, records: list[str]) -> str:
    """Append new API records under a review-pending heading."""
    marker = "## Coverage and review notes"
    review_heading = "## API records requiring review"
    coverage_start = content.find(marker)
    section_end = len(content) if coverage_start == -1 else coverage_start
    review_start = content.find(review_heading)
    rendered_records = "\n\n".join(record.rstrip() for record in records)

    if review_start != -1 and review_start < section_end:
        existing_section = content[:section_end].rstrip()
        suffix = content[section_end:]
        return existing_section + "\n\n" + rendered_records + "\n\n" + suffix.lstrip()

    heading = review_heading + "\n\n"
    addition = heading + rendered_records + "\n\n"
    if coverage_start == -1:
        return content.rstrip() + "\n\n" + addition
    prefix = content[:coverage_start].rstrip()
    suffix = content[coverage_start:]
    return prefix + "\n\n" + addition + suffix
