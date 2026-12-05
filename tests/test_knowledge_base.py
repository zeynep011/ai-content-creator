from pathlib import Path

import pytest

from src.knowledge_base import (
    ResearchKnowledgeBaseError,
    load_research_records,
    upsert_research_records,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def research_path(tmp_path: Path) -> Path:
    path = tmp_path / "research.md"
    path.write_text(
        "# Curated Scientific Research\n\n"
        "Evidence summaries need human review.\n\n"
        "## M-001 — Praise and Motivation\n\n"
        "### PMID: 12345 — Existing title\n\n"
        "- **Stable source ID:** PMID:12345\n"
        "- **Parenting myth ID:** M-001\n"
        "- **Article title:** Existing title\n"
        "- **Authors:** Existing author\n"
        "- **Publication year:** 2020\n"
        "- **DOI:** 10.0000/example\n"
        "- **PMID:** 12345\n"
        "- **Source URL:** https://pubmed.ncbi.nlm.nih.gov/12345/\n"
        "- **Available abstract or authorised excerpt:** Existing abstract\n"
        "- **Findings:** Human-reviewed finding\n"
        "- **Limitations:** Human-reviewed limitation\n"
        "- **Evidence type:** Randomized trial\n"
        "- **Relevant age group:** Ages 8-10\n"
        "- **Retrieval date:** 2026-01-01\n"
        "- **Original API query:** child motivation\n\n"
        "### PMID: 23456 — Second title\n\n"
        "- **Stable source ID:** PMID:23456\n"
        "- **Parenting myth ID:** M-001\n"
        "- **Article title:** Second title\n"
        "- **Authors:** Second author\n"
        "- **Publication year:** 2021\n"
        "- **PMID:** 23456\n\n"
        "## Coverage and review notes\n\n"
        "- Team review is required.\n",
        encoding="utf-8",
    )
    return path


def test_loads_metadata_from_existing_markdown_record_format(
    research_path: Path,
) -> None:
    records = load_research_records(research_path)

    assert [record["source_id"] for record in records] == [
        "PMID:12345",
        "PMID:23456",
    ]
    assert records[0]["research_findings"] == "Human-reviewed finding"
    assert records[0]["Original API query"] == "child motivation"


def test_refresh_keeps_all_checked_in_curated_research_records(
    tmp_path: Path,
) -> None:
    source_path = PROJECT_ROOT / "knowledge_base" / "secondary" / "research.md"
    research_path = tmp_path / "research.md"
    original_content = source_path.read_text(encoding="utf-8")
    research_path.write_text(original_content, encoding="utf-8")

    original_records = load_research_records(research_path)
    updated_records = upsert_research_records(
        research_path,
        [
            {
                "source_id": "PMID:9686450",
                "myth_id": "M-001",
                "title": original_records[0]["title"],
                "authors": "Refreshed author metadata",
                "retrieval_date": "2026-12-05",
            }
        ],
    )

    assert len(updated_records) == len(original_records) == 3
    updated_by_id = {record["source_id"]: record for record in updated_records}
    original_by_id = {record["source_id"]: record for record in original_records}
    assert updated_by_id["PMID:9686450"]["authors"] == "Refreshed author metadata"
    assert updated_by_id["PMID:9686450"]["research_findings"] == original_by_id[
        "PMID:9686450"
    ]["research_findings"]
    assert "PMID:23398552" in updated_by_id
    assert "PMID:29172567" in updated_by_id
    assert "Coverage and review notes" in research_path.read_text(encoding="utf-8")


def test_upsert_refreshes_source_metadata_and_preserves_curated_fields(
    research_path: Path,
) -> None:
    original_content = research_path.read_text(encoding="utf-8")

    records = upsert_research_records(
        research_path,
        [
            {
                "source_id": "PMID:12345",
                "myth_id": "M-001",
                "title": "Updated title",
                "authors": "Updated author",
                "publication_year": "2021",
                "doi": "10.0000/updated",
                "abstract_or_excerpt": "Updated abstract.",
                "retrieval_date": "2026-12-05",
                "research_findings": "API must not replace human review.",
            }
        ],
    )

    assert len(records) == 2
    record = records[0]
    assert record["title"] == "Updated title"
    assert record["authors"] == "Updated author"
    assert record["publication_year"] == "2021"
    assert record["doi"] == "10.0000/updated"
    assert record["research_findings"] == "Human-reviewed finding"
    assert record["research_limitations"] == "Human-reviewed limitation"
    assert record["evidence_type"] == "Randomized trial"
    assert record["relevant_age_group"] == "Ages 8-10"
    assert record["Original API query"] == "child motivation"
    assert "Evidence summaries need human review." in research_path.read_text(
        encoding="utf-8"
    )
    assert "- Team review is required." in research_path.read_text(encoding="utf-8")
    assert "### PMID: 12345 — Updated title" in research_path.read_text(
        encoding="utf-8"
    )
    assert len(load_research_records(research_path)) == 2
    assert original_content != research_path.read_text(encoding="utf-8")


def test_upsert_preserves_metadata_when_provider_omits_fields(
    research_path: Path,
) -> None:
    records = upsert_research_records(
        research_path,
        [
            {
                "source_id": "PMID:12345",
                "myth_id": "M-001",
                "title": "Existing title",
                "doi": "",
                "pmid": "12345",
                "abstract_or_excerpt": None,
                "retrieval_date": "2026-12-05",
            }
        ],
    )

    assert records[0]["doi"] == "10.0000/example"
    assert records[0]["abstract_or_excerpt"] == "Existing abstract"
    assert records[0]["retrieval_date"] == "2026-12-05"


@pytest.mark.parametrize(
    "record, message",
    [
        ({"myth_id": "M-001", "title": "Missing source"}, "source_id"),
        ({"source_id": "PMID:1", "title": "Missing myth"}, "myth_id"),
        ({"source_id": "PMID:1", "myth_id": "M-001"}, "title"),
    ],
)
def test_upsert_rejects_invalid_records(
    research_path: Path, record: dict[str, str], message: str
) -> None:
    with pytest.raises(ResearchKnowledgeBaseError, match=message):
        upsert_research_records(research_path, [record])


def test_missing_research_document_has_clear_error(tmp_path: Path) -> None:
    with pytest.raises(ResearchKnowledgeBaseError, match="Could not read"):
        load_research_records(tmp_path / "missing.md")
