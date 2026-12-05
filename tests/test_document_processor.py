from pathlib import Path

import pytest

from src.document_processor import (
    DocumentProcessingError,
    load_knowledge_bases,
)


@pytest.fixture
def knowledge_base_paths(tmp_path: Path) -> tuple[Path, Path]:
    primary_path = tmp_path / "primary"
    secondary_path = tmp_path / "secondary"
    (primary_path / "past_content").mkdir(parents=True)
    secondary_path.mkdir()
    (primary_path / "brand_guidelines.md").write_text(
        "# Brand\nFriendly tone.", encoding="utf-8"
    )
    (primary_path / "product_specs.md").write_text(
        "# Services\nParenting support.", encoding="utf-8"
    )
    (primary_path / "past_content" / "caption.md").write_text(
        "# Example caption\nAn approved example.", encoding="utf-8"
    )
    (secondary_path / "research.md").write_text(
        "# Research\nReviewed evidence.", encoding="utf-8"
    )
    return primary_path, secondary_path


def test_loads_both_knowledge_bases_and_nested_markdown(
    knowledge_base_paths: tuple[Path, Path],
) -> None:
    primary_path, secondary_path = knowledge_base_paths

    documents = load_knowledge_bases(primary_path, secondary_path)

    brand_document = documents["primary"]["brand_guidelines.md"]
    assert brand_document.content.startswith("# Brand")
    assert brand_document.html_content.startswith("<h1>Brand</h1>")
    assert documents["primary"]["product_specs.md"].content.startswith("# Services")
    assert documents["primary"]["past_content/caption.md"].content.startswith(
        "# Example caption"
    )
    assert documents["secondary"]["research.md"].content.startswith("# Research")


@pytest.mark.parametrize(
    ("base_name", "relative_path"),
    [
        ("primary", "brand_guidelines.md"),
        ("primary", "product_specs.md"),
        ("secondary", "research.md"),
    ],
)
def test_rejects_missing_required_files(
    knowledge_base_paths: tuple[Path, Path],
    base_name: str,
    relative_path: str,
) -> None:
    primary_path, secondary_path = knowledge_base_paths
    root = primary_path if base_name == "primary" else secondary_path
    (root / relative_path).unlink()

    with pytest.raises(DocumentProcessingError, match="Required .* file is missing"):
        load_knowledge_bases(primary_path, secondary_path)


def test_rejects_missing_reference_markdown(
    knowledge_base_paths: tuple[Path, Path],
) -> None:
    primary_path, secondary_path = knowledge_base_paths
    (primary_path / "past_content" / "caption.md").unlink()

    with pytest.raises(DocumentProcessingError, match="reference document"):
        load_knowledge_bases(primary_path, secondary_path)


@pytest.mark.parametrize(
    ("base_name", "relative_path"),
    [
        ("primary", "brand_guidelines.md"),
        ("secondary", "research.md"),
    ],
)
def test_rejects_empty_required_files(
    knowledge_base_paths: tuple[Path, Path],
    base_name: str,
    relative_path: str,
) -> None:
    primary_path, secondary_path = knowledge_base_paths
    root = primary_path if base_name == "primary" else secondary_path
    (root / relative_path).write_text(" \n\t", encoding="utf-8")

    with pytest.raises(DocumentProcessingError, match="file is empty"):
        load_knowledge_bases(primary_path, secondary_path)


def test_rejects_unreadable_file(
    knowledge_base_paths: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    primary_path, secondary_path = knowledge_base_paths
    unreadable_path = primary_path / "brand_guidelines.md"
    original_read_text = Path.read_text

    def fail_for_unreadable_path(
        path: Path, *args: object, **kwargs: object
    ) -> str:
        if path == unreadable_path:
            raise PermissionError("access denied")
        return original_read_text(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", fail_for_unreadable_path)

    with pytest.raises(DocumentProcessingError, match="Could not read.*brand_guidelines"):
        load_knowledge_bases(primary_path, secondary_path)


def test_rejects_invalid_utf8(
    knowledge_base_paths: tuple[Path, Path],
) -> None:
    primary_path, secondary_path = knowledge_base_paths
    (primary_path / "brand_guidelines.md").write_bytes(b"\xff")

    with pytest.raises(DocumentProcessingError, match="Could not read"):
        load_knowledge_bases(primary_path, secondary_path)
