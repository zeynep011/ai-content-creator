"""Acceptance tests for FR-02 research feasibility evidence."""

import json
import os
import re
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MYTH_CONFIG = PROJECT_ROOT / "config" / "predefined_myths.json"
RESEARCH_FILE = PROJECT_ROOT / "knowledge_base" / "secondary" / "research.md"
EUROPE_PMC_URL = (
    "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
    "?query=EXT_ID:9686450%20AND%20SRC:MED&format=json&pageSize=1"
)


def _load_myths() -> dict[str, object]:
    """Load the predefined myth configuration."""
    return json.loads(MYTH_CONFIG.read_text(encoding="utf-8"))


def _m001_research_record() -> str:
    """Return the curated M-001 research record."""
    research = RESEARCH_FILE.read_text(encoding="utf-8")
    records = re.split(r"(?=^### PMID: )", research, flags=re.MULTILINE)
    matching_records = [
        record
        for record in records
        if "**Parenting myth ID:** M-001" in record
    ]
    assert matching_records, "No curated evidence record was found for M-001."
    return matching_records[0]


def test_fr02_identifies_relevant_evidence_for_predefined_myth() -> None:
    """Verify that a traceable research record is relevant to M-001."""
    myths = _load_myths()
    configured_myth = next(myth for myth in myths["myths"] if myth["id"] == "M-001")
    record = _m001_research_record()

    assert configured_myth["statement"] in (
        "Praising children for being smart makes them more motivated to learn."
    )
    assert all(term in record.lower() for term in ("praise", "motivation"))
    assert "Findings" in record
    assert re.search(r"\*\*PMID:\*\* 9686450", record)
    assert re.search(r"\*\*Source URL:\*\* https://", record)


def test_fr02_documents_metadata_limitations_and_age_applicability() -> None:
    """Verify the evidence record supports a bounded 3-12 audience decision."""
    record = _m001_research_record()

    for field in (
        "Article title",
        "Authors",
        "Publication year",
        "DOI",
        "PMID",
        "Source URL",
        "Available abstract or authorised excerpt",
        "Findings",
        "Limitations",
        "Evidence type",
        "Relevant age group",
        "Retrieval date",
    ):
        assert re.search(rf"^- \*\*{re.escape(field)}:\*\* .+", record, re.MULTILINE)

    assert "approximately 10–11 years" in record
    assert "Do not generalise this record to ages 3–9 or 12" in record


@pytest.mark.skipif(
    os.getenv("RUN_LIVE_EUROPE_PMC_TESTS") != "1",
    reason="Set RUN_LIVE_EUROPE_PMC_TESTS=1 to run the live Europe PMC smoke test.",
)
def test_fr02_europe_pmc_response_is_parseable() -> None:
    """Verify a live Europe PMC response can be parsed for the known PMID."""
    request = Request(EUROPE_PMC_URL, headers={"Accept": "application/json"})
    try:
        with urlopen(request, timeout=10) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError) as error:
        pytest.fail(f"Europe PMC request failed: {error}")

    assert isinstance(payload, dict)
    assert isinstance(payload.get("hitCount"), int)
    result_list = payload.get("resultList")
    assert isinstance(result_list, dict)
    results = result_list.get("result")
    assert isinstance(results, list) and results
    assert results[0].get("pmid") == "9686450"
