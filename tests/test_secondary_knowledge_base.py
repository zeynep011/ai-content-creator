import json
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MYTH_CONFIG = PROJECT_ROOT / "config" / "predefined_myths.json"
RESEARCH_FILE = PROJECT_ROOT / "knowledge_base" / "secondary" / "research.md"


def test_predefined_myth_configuration_is_valid_and_separate():
    """Myth definitions and search terms live in a separate configuration file."""
    config = json.loads(MYTH_CONFIG.read_text(encoding="utf-8"))
    myths = config["myths"]

    assert {myth["id"] for myth in myths} == {"M-001", "M-002", "M-003"}
    assert all(
        myth["statement"] and myth["search_keywords"]
        for myth in myths
    )

    research = RESEARCH_FILE.read_text(encoding="utf-8")
    assert "search_keywords" not in research
    assert "predefined_myths.json" in research


def test_curated_research_records_preserve_required_metadata():
    """Each research record has traceable source and evidence metadata."""
    research = RESEARCH_FILE.read_text(encoding="utf-8")
    records = re.split(r"(?=^### PMID: )", research, flags=re.MULTILINE)[1:]
    required_fields = (
        "Stable source ID",
        "Parenting myth ID",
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
    )

    assert len(records) == 3
    source_ids = []
    for record in records:
        heading_id = re.match(r"### PMID: (\d+) — ", record)
        stable_id = re.search(
            r"^- \*\*Stable source ID:\*\* PMID:(\d+)$",
            record,
            re.MULTILINE,
        )
        pmid = re.search(r"^- \*\*PMID:\*\* (\d+)$", record, re.MULTILINE)

        assert heading_id and stable_id and pmid
        assert heading_id.group(1) == stable_id.group(1) == pmid.group(1)
        source_ids.append(stable_id.group(1))
        for field in required_fields:
            field_pattern = rf"^- \*\*{re.escape(field)}:\*\* .+"
            assert re.search(field_pattern, record, re.MULTILINE)
    assert len(source_ids) == len(set(source_ids))


def test_research_records_reference_configured_myths():
    """Research records only refer to myth IDs defined in the configuration."""
    config = json.loads(MYTH_CONFIG.read_text(encoding="utf-8"))
    configured_ids = {myth["id"] for myth in config["myths"]}
    research = RESEARCH_FILE.read_text(encoding="utf-8")
    referenced_ids = set(
        re.findall(
            r"^- \*\*Parenting myth ID:\*\* (M-\d+)$",
            research,
            re.MULTILINE,
        )
    )

    assert referenced_ids
    assert referenced_ids <= configured_ids
