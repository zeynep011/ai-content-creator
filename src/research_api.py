"""Europe PMC research retrieval and refresh integration."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from src.knowledge_base import ResearchKnowledgeBaseError, upsert_research_records


EUROPE_PMC_SEARCH_URL = (
    "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
)


class ResearchApiError(Exception):
    """Raised when Europe PMC returns an error or an invalid response."""


def load_myth_configuration(config_path: str | Path) -> dict[str, dict[str, str]]:
    """Read predefined myth IDs and search terms from separate JSON config."""
    path = Path(config_path)
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ResearchApiError(
            f"Could not load myth configuration {path}: {error}"
        ) from error

    myths = payload.get("myths") if isinstance(payload, dict) else None
    if not isinstance(myths, list):
        raise ResearchApiError(
            f"Myth configuration must contain a 'myths' list: {path}"
        )

    configuration: dict[str, dict[str, str]] = {}
    for myth in myths:
        if not isinstance(myth, dict):
            raise ResearchApiError(f"Invalid myth entry in {path}.")
        myth_id = myth.get("id")
        keywords = myth.get("search_keywords")
        title = myth.get("statement")
        category = myth.get("category")
        if (
            not isinstance(myth_id, str)
            or not myth_id.strip()
            or not isinstance(title, str)
            or not title.strip()
            or not isinstance(category, str)
            or not category.strip()
            or not isinstance(keywords, list)
            or not keywords
            or not all(
                isinstance(keyword, str) and keyword.strip()
                for keyword in keywords
            )
        ):
            raise ResearchApiError(
                f"Each myth entry in {path} needs id, category, statement, "
                "and a non-empty search_keywords list."
            )
        if myth_id in configuration:
            raise ResearchApiError(f"Duplicate myth_id in {path}: {myth_id}")
        configuration[myth_id] = {
            "myth_id": myth_id,
            "title": title,
            "category": category,
            "search_terms": " OR ".join(f'"{keyword}"' for keyword in keywords),
        }
    return configuration


def fetch_europe_pmc_records(
    search_terms: str,
    myth_id: str,
    *,
    limit: int = 10,
    timeout_seconds: float = 10.0,
    retrieval_date: str | None = None,
) -> list[dict[str, Any]]:
    """Retrieve citation metadata and abstracts from Europe PMC."""
    if not search_terms.strip():
        raise ValueError("search_terms must not be empty.")
    if not myth_id.strip():
        raise ValueError("myth_id must not be empty.")
    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100.")
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be greater than zero.")

    parameters = urlencode(
        {
            "query": search_terms,
            "format": "json",
            "resultType": "core",
            "pageSize": limit,
        }
    )
    request = Request(
        f"{EUROPE_PMC_SEARCH_URL}?{parameters}",
        headers={"Accept": "application/json", "User-Agent": "AIContentCreator/1.0"},
    )
    try:
        with urlopen(request, timeout=timeout_seconds) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (
        URLError,
        TimeoutError,
        OSError,
        UnicodeDecodeError,
        json.JSONDecodeError,
    ) as error:
        raise ResearchApiError(f"Europe PMC request failed: {error}") from error

    try:
        results = payload["resultList"]["result"]
    except (TypeError, KeyError) as error:
        raise ResearchApiError(
            "Europe PMC returned an invalid search response."
        ) from error
    if not isinstance(results, list):
        raise ResearchApiError("Europe PMC returned an invalid result list.")

    retrieved_on = retrieval_date or date.today().isoformat()
    records = []
    for item in results:
        if not isinstance(item, dict):
            continue
        record = _normalize_europe_pmc_result(item, myth_id, retrieved_on)
        if record is not None:
            records.append(record)
    return records


def refresh_research_from_europe_pmc(
    myth_id: str,
    config_path: str | Path,
    research_path: str | Path,
    *,
    limit: int = 10,
    timeout_seconds: float = 10.0,
) -> list[dict[str, Any]]:
    """Refresh one myth's research without writing predefined myth settings."""
    myths = load_myth_configuration(config_path)
    if myth_id not in myths:
        raise ResearchApiError(f"Unknown predefined myth ID: {myth_id}")
    myth = myths[myth_id]
    records = fetch_europe_pmc_records(
        myth["search_terms"],
        myth_id,
        limit=limit,
        timeout_seconds=timeout_seconds,
    )
    try:
        return upsert_research_records(research_path, records)
    except ResearchKnowledgeBaseError as error:
        raise ResearchApiError(str(error)) from error


def _normalize_europe_pmc_result(
    item: dict[str, Any], myth_id: str, retrieval_date: str
) -> dict[str, Any] | None:
    """Map an Europe PMC result to the stable local evidence record schema."""
    pmid = _optional_text(item.get("pmid"))
    doi = _optional_text(item.get("doi"))
    europe_pmc_id = _optional_text(item.get("id"))
    source = _optional_text(item.get("source"))
    if pmid:
        source_id = f"PMID:{pmid}"
        source_url = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
    elif doi:
        source_id = f"DOI:{doi}"
        source_url = f"https://doi.org/{doi}"
    elif source and europe_pmc_id:
        source_id = f"{source}:{europe_pmc_id}"
        source_url = f"https://europepmc.org/article/{source}/{europe_pmc_id}"
    else:
        return None

    title = _optional_text(item.get("title"))
    if not title:
        return None
    abstract = _optional_text(item.get("abstractText"))
    return {
        "source_id": source_id,
        "myth_id": myth_id,
        "title": title,
        "authors": _optional_text(item.get("authorString")),
        "publication_year": _optional_text(item.get("pubYear")),
        "doi": doi,
        "pmid": pmid,
        "source_url": source_url,
        "abstract_or_excerpt": abstract,
        "retrieval_date": retrieval_date,
        "provider": "Europe PMC",
    }


def _optional_text(value: Any) -> str:
    """Return a stripped string for non-empty provider fields."""
    if value is None:
        return ""
    if isinstance(value, (str, int, float)):
        return str(value).strip()
    return ""
