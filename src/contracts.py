"""Typed interfaces shared by pipeline components.

Implementations belong to the document, research, LLM, and pipeline modules.
"""

from pathlib import Path
from typing import Protocol

from src.schemas import (
    ContentBrief,
    InstagramPostDraft,
    MythDefinition,
    ResearchRecord,
)


class ResearchLoader(Protocol):
    """Load normalized research records from a source."""

    def __call__(self, path: Path) -> list[ResearchRecord]:
        ...


class MythLoader(Protocol):
    """Load one predefined myth definition."""

    def __call__(self, myth_id: str, config_path: Path) -> MythDefinition:
        ...


class BriefBuilder(Protocol):
    """Build a structured content brief."""

    def __call__(
        self,
        myth: MythDefinition,
        research: list[ResearchRecord],
        brand_context: str,
    ) -> ContentBrief:
        ...


class PostBuilder(Protocol):
    """Build a draft Instagram post from a content brief."""

    def __call__(
        self,
        brief: ContentBrief,
        brand_context: str,
    ) -> InstagramPostDraft:
        ...
