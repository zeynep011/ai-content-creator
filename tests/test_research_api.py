import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

from src.research_api import (
    EUROPE_PMC_SEARCH_URL,
    ResearchApiError,
    fetch_europe_pmc_records,
    load_myth_configuration,
    refresh_research_from_europe_pmc,
)


class _FakeResponse:
    def __init__(self, payload: dict[str, object]) -> None:
        self.payload = payload

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self) -> bytes:
        return json.dumps(self.payload).encode("utf-8")


@pytest.fixture
def myth_config_path(tmp_path: Path) -> Path:
    path = tmp_path / "predefined_myths.json"
    path.write_text(
        json.dumps(
            {
                "myths": [
                    {
                        "id": "M-001",
                        "category": "Praise and Motivation",
                        "statement": "Praise myth",
                        "search_keywords": ["intelligence praise", "effort praise"],
                    }
                ]
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return path


def test_load_myth_configuration_returns_separate_settings(
    myth_config_path: Path,
) -> None:
    myths = load_myth_configuration(myth_config_path)

    assert myths["M-001"]["search_terms"] == (
        '"intelligence praise" OR "effort praise"'
    )


def test_fetch_europe_pmc_maps_metadata_and_abstract(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    payload = {
        "resultList": {
            "result": [
                {
                    "pmid": "12345",
                    "doi": "10.0000/example",
                    "id": "12345",
                    "source": "MED",
                    "title": "A study title",
                    "authorString": "A. Author; B. Author",
                    "pubYear": "2024",
                    "abstractText": "A study abstract.",
                },
                {"pmid": "23456", "title": "Partial metadata title"},
                {"id": "no-stable-id", "title": "Skip this result"},
            ]
        }
    }
    observed: dict[str, object] = {}

    def fake_urlopen(request: object, timeout: float) -> _FakeResponse:
        observed["url"] = request.full_url
        observed["timeout"] = timeout
        return _FakeResponse(payload)

    monkeypatch.setattr("src.research_api.urlopen", fake_urlopen)

    records = fetch_europe_pmc_records(
        "child praise", "M-001", limit=5, timeout_seconds=3.0,
        retrieval_date="2026-12-05",
    )

    assert len(records) == 2
    assert records[0] == {
        "source_id": "PMID:12345",
        "myth_id": "M-001",
        "title": "A study title",
        "authors": "A. Author; B. Author",
        "publication_year": "2024",
        "doi": "10.0000/example",
        "pmid": "12345",
        "source_url": "https://pubmed.ncbi.nlm.nih.gov/12345/",
        "abstract_or_excerpt": "A study abstract.",
        "retrieval_date": "2026-12-05",
        "provider": "Europe PMC",
    }
    assert records[1]["source_id"] == "PMID:23456"
    assert records[1]["authors"] == ""
    assert records[1]["abstract_or_excerpt"] == ""
    assert observed["timeout"] == 3.0
    parsed_url = urlparse(str(observed["url"]))
    assert parsed_url.scheme == "https"
    assert parsed_url.netloc == "www.ebi.ac.uk"
    assert parsed_url.path == urlparse(EUROPE_PMC_SEARCH_URL).path
    assert parse_qs(parsed_url.query)["query"] == ["child praise"]


@pytest.mark.parametrize(
    "search_terms, myth_id, limit, timeout",
    [("", "M-001", 10, 10), ("terms", "", 10, 10),
     ("terms", "M-001", 0, 10), ("terms", "M-001", 10, 0)],
)
def test_fetch_europe_pmc_rejects_invalid_inputs(
    search_terms: str, myth_id: str, limit: int, timeout: float
) -> None:
    with pytest.raises(ValueError):
        fetch_europe_pmc_records(
            search_terms, myth_id, limit=limit, timeout_seconds=timeout
        )


def test_fetch_europe_pmc_reports_network_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_urlopen(request: object, timeout: float) -> None:
        raise TimeoutError("request timed out")

    monkeypatch.setattr("src.research_api.urlopen", fail_urlopen)

    with pytest.raises(ResearchApiError, match="request failed"):
        fetch_europe_pmc_records("child praise", "M-001")


def test_fetch_europe_pmc_reports_invalid_response(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        "src.research_api.urlopen",
        lambda request, timeout: _FakeResponse({"unexpected": []}),
    )

    with pytest.raises(ResearchApiError, match="invalid search response"):
        fetch_europe_pmc_records("child praise", "M-001")


def test_refresh_updates_research_and_leaves_myth_config_unchanged(
    myth_config_path: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    research_path = tmp_path / "research.md"
    research_path.write_text("# Research\n", encoding="utf-8")
    original_config = myth_config_path.read_bytes()

    def fake_fetch(
        search_terms: str,
        myth_id: str,
        **kwargs: object,
    ) -> list[dict[str, object]]:
        assert search_terms == '"intelligence praise" OR "effort praise"'
        assert myth_id == "M-001"
        return [
            {
                "source_id": "PMID:999",
                "myth_id": myth_id,
                "title": "New research",
                "pmid": "999",
                "retrieval_date": "2026-12-05",
            }
        ]

    monkeypatch.setattr("src.research_api.fetch_europe_pmc_records", fake_fetch)

    records = refresh_research_from_europe_pmc(
        "M-001", myth_config_path, research_path
    )

    assert [record["source_id"] for record in records] == ["PMID:999"]
    assert myth_config_path.read_bytes() == original_config
    research_content = research_path.read_text(encoding="utf-8")
    assert "- **Stable source ID:** PMID:999" in research_content
    assert "- **Curation status:** Needs review" in research_content


def test_refresh_rejects_unknown_myth_without_calling_api(
    myth_config_path: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail_fetch(*args: object, **kwargs: object) -> list[dict[str, object]]:
        raise AssertionError("API must not be called for an unknown myth")

    monkeypatch.setattr("src.research_api.fetch_europe_pmc_records", fail_fetch)

    with pytest.raises(ResearchApiError, match="Unknown predefined myth"):
        refresh_research_from_europe_pmc(
            "M-999", myth_config_path, tmp_path / "research.md"
        )
