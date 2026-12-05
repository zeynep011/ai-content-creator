"""Load and validate the project's primary and secondary Markdown sources."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import markdown


class DocumentProcessingError(ValueError):
    """Raised when required knowledge base documents cannot be loaded."""


@dataclass(frozen=True)
class MarkdownDocument:
    """A Markdown source and its parsed HTML representation."""

    content: str
    html_content: str


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PRIMARY_KNOWLEDGE_BASE = PROJECT_ROOT / "knowledge_base" / "primary"
SECONDARY_KNOWLEDGE_BASE = PROJECT_ROOT / "knowledge_base" / "secondary"

_REQUIRED_PRIMARY_FILES = ("brand_guidelines.md", "product_specs.md")
_REQUIRED_SECONDARY_FILES = ("research.md",)
_REFERENCE_CONTENT_DIRECTORY = "past_content"


def load_knowledge_bases(
    primary_path: str | Path = PRIMARY_KNOWLEDGE_BASE,
    secondary_path: str | Path = SECONDARY_KNOWLEDGE_BASE,
) -> dict[str, dict[str, MarkdownDocument]]:
    """Load Markdown files, grouped by knowledge base and relative path.

    Each document retains its original Markdown for prompt use and includes
    parsed HTML for structured downstream processing. Every Markdown file
    found is required to be readable and non-empty. The primary base must
    include its brand and product documents and at least one reference
    Markdown file under ``past_content``; the secondary base must include
    ``research.md``.
    """
    primary_root = Path(primary_path)
    secondary_root = Path(secondary_path)

    primary_documents = _load_markdown_directory(
        primary_root,
        required_files=_REQUIRED_PRIMARY_FILES,
        base_name="primary",
    )
    secondary_documents = _load_markdown_directory(
        secondary_root,
        required_files=_REQUIRED_SECONDARY_FILES,
        base_name="secondary",
    )

    reference_prefix = f"{_REFERENCE_CONTENT_DIRECTORY}/"
    if not any(path.startswith(reference_prefix) for path in primary_documents):
        raise DocumentProcessingError(
            "Primary knowledge base is missing a Markdown reference document "
            f"under {primary_root / _REFERENCE_CONTENT_DIRECTORY}."
        )

    return {
        "primary": primary_documents,
        "secondary": secondary_documents,
    }


def _load_markdown_directory(
    root: Path,
    *,
    required_files: tuple[str, ...],
    base_name: str,
) -> dict[str, MarkdownDocument]:
    """Read and validate Markdown files under one knowledge base root."""
    if not root.is_dir():
        raise DocumentProcessingError(
            f"The {base_name} knowledge base directory is missing or unreadable: "
            f"{root}"
        )

    for relative_path in required_files:
        required_path = root / relative_path
        if not required_path.is_file():
            raise DocumentProcessingError(
                f"Required {base_name} knowledge base file is missing: "
                f"{required_path}"
            )

    markdown_paths = _find_markdown_files(root)
    documents: dict[str, MarkdownDocument] = {}
    for markdown_path in markdown_paths:
        relative_path = markdown_path.relative_to(root).as_posix()
        try:
            content = markdown_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            raise DocumentProcessingError(
                f"Could not read {base_name} knowledge base file "
                f"{markdown_path}: {error}"
            ) from error

        if not content.strip():
            raise DocumentProcessingError(
                f"Required {base_name} knowledge base file is empty: "
                f"{markdown_path}"
            )
        documents[relative_path] = MarkdownDocument(
            content=content,
            html_content=markdown.markdown(content),
        )

    return documents


def _find_markdown_files(root: Path) -> list[Path]:
    """Find Markdown files recursively and report directory read failures."""
    markdown_paths: list[Path] = []

    def raise_walk_error(error: OSError) -> None:
        raise DocumentProcessingError(
            f"Could not read knowledge base directory {root}: {error}"
        ) from error

    try:
        for directory, _, filenames in os.walk(root, onerror=raise_walk_error):
            markdown_paths.extend(
                Path(directory) / filename
                for filename in filenames
                if filename.lower().endswith(".md")
            )
    except OSError as error:
        raise DocumentProcessingError(
            f"Could not read knowledge base directory {root}: {error}"
        ) from error

    return sorted(markdown_paths)
