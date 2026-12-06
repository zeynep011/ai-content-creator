"""Tests for the isolated draft preview renderer."""

from pathlib import Path

from src.post_preview import create_post_preview


def test_create_post_preview_renders_draft_fields(tmp_path: Path) -> None:
    research_path = tmp_path / "research.md"
    research_path.write_text(
        "### PMID: 1 — Praise study\n\n"
        "- **Stable source ID:** PMID:1\n"
        "- **Article title:** Praise study\n"
        "- **Authors:** A. Researcher\n"
        "- **Publication year:** 1998\n"
        "- **PMID:** 1\n"
        "- **Limitations:** Older children only.\n"
        "- **Relevant age group:** Children aged 10-11.\n",
        encoding="utf-8",
    )
    draft_path = tmp_path / "instagram_draft_M-001.txt"
    draft_path.write_text(
        "Status: draft\n"
        "Generated at: 2026-12-06T00:00:00+00:00\n\n"
        "Does calling your child smart help them learn?\n\n"
        "A caption with <safe> text.\n\n"
        "This content is educational and does not constitute clinical advice.\n\n"
        "#Parenting #ChildPsychology #Learning\n\n"
        "Sources: PMID:1\n",
        encoding="utf-8",
    )

    preview_path = create_post_preview(
        draft_path,
        research_document=research_path,
    )
    rendered = preview_path.read_text(encoding="utf-8")

    assert preview_path.name == "instagram_draft_M-001_preview.html"
    assert "Does calling your child smart help them learn?" in rendered
    assert "&lt;safe&gt;" in rendered
    assert "#Parenting #ChildPsychology #Learning" in rendered
    assert "#244B4A" in rendered
    assert "DRAFT — HUMAN REVIEW REQUIRED" in rendered
    assert "Research references — for human review only" in rendered
    assert "Children aged 10-11." in rendered
    assert "Older children only." in rendered


def test_create_post_preview_rejects_incomplete_draft(tmp_path: Path) -> None:
    draft_path = tmp_path / "draft.txt"
    draft_path.write_text("Status: draft\n\nOnly a headline\n", encoding="utf-8")

    try:
        create_post_preview(draft_path)
    except RuntimeError as error:
        assert "headline, caption, and hashtags" in str(error)
    else:
        raise AssertionError("Expected incomplete draft to be rejected")
