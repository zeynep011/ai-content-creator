"""Run a minimal live Europe PMC feasibility check for the predefined myths.

This is a one-off FR-02 check, not the production research API wrapper.
It intentionally does not create schemas, fixtures, mocks, or persisted research records.
"""

from __future__ import annotations

import json
import sys
import time
from urllib.error import HTTPError
from urllib.parse import quote_plus
from urllib.request import Request, urlopen


EUROPE_PMC_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
TARGET_AGE_RANGE = "children aged 3-12"
MAX_TRANSIENT_RETRIES = 2

MYTHS = (
    (
        "M-001",
        "Praising children for being smart makes them more motivated to learn.",
        '("person praise" OR "ability praise" OR "intelligence praise" OR "trait praise") '
        'AND ("process praise" OR "effort praise" OR motivation OR persistence) '
        'AND (child* OR preschool* OR "elementary school" OR "fifth grade")',
    ),
)


def check_myth(myth_id: str, myth: str, keywords: str) -> dict[str, object]:
    """Query Europe PMC once and return only feasibility evidence."""
    query = f"({keywords})"
    url = (
        f"{EUROPE_PMC_URL}?query={quote_plus(query)}"
        "&format=json&resultType=core&pageSize=5"
    )
    request = Request(
        url,
        headers={
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "en-US,en;q=0.9",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36",
            "Connection": "close",
        },
    )

    for attempt in range(MAX_TRANSIENT_RETRIES + 1):
        try:
            with urlopen(request, timeout=20) as response:
                status = response.status
                payload = json.loads(response.read().decode("utf-8"))
            break
        except HTTPError as error:
            if error.code not in {502, 503, 504} or attempt == MAX_TRANSIENT_RETRIES:
                raise
            time.sleep(2**attempt)

    results = payload.get("resultList", {}).get("result", [])
    if isinstance(results, dict):
        results = [results]

    records = []
    for result in results[:5]:
        records.append(
            {
                "source_id": result.get("pmid") or result.get("doi") or result.get("id"),
                "title": result.get("title"),
                "authors": result.get("authorString"),
                "publication_year": result.get("pubYear"),
                "journal": result.get("journalTitle"),
                "volume": result.get("journalVolume"),
                "issue": result.get("issue"),
                "pages": result.get("pageInfo"),
                "publication_types": result.get("pubType"),
                "pmid": result.get("pmid"),
                "doi": result.get("doi"),
                "abstract": result.get("abstractText"),
            }
        )

    return {
        "myth_id": myth_id,
        "myth": myth,
        "keywords": keywords,
        "http_status": status,
        "parseable_json": isinstance(payload, dict),
        "hit_count": payload.get("hitCount", 0),
        "sorting": "Europe PMC default relevance ranking",
        "records": records,
        "manual_review_required": (
            f"Verify findings, limitations, evidence type, and applicability to {TARGET_AGE_RANGE}; "
            "do not infer a verdict from titles alone."
        ),
    }


def main() -> int:
    """Run the three bounded feasibility queries and print JSON."""
    report = []
    for myth_id, myth, keywords in MYTHS:
        try:
            report.append(check_myth(myth_id, myth, keywords))
        except Exception as error:  # A feasibility check should report, not hide, API failures.
            report.append(
                {
                    "myth_id": myth_id,
                    "myth": myth,
                    "keywords": keywords,
                    "error": f"{type(error).__name__}: {error}",
                }
            )

    print(json.dumps({"endpoint": EUROPE_PMC_URL, "results": report}, indent=2))
    return 0 if any(item.get("parseable_json") and item.get("hit_count", 0) for item in report) else 1


if __name__ == "__main__":
    sys.exit(main())
