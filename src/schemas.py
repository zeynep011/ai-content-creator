"""Shared Pydantic data contracts for the content-generation pipeline.

This module owns structural validation only. Content quality rules, scientific
judgement, and API-specific response handling belong to their respective
application layers.
"""

from datetime import date, datetime
from enum import StrEnum
from typing import Any, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class ContractModel(BaseModel):
    """Base model with strict handling of unexpected contract fields."""

    model_config = ConfigDict(extra="forbid")


class MythDefinition(ContractModel):
    """A predefined parenting myth and its research keywords."""

    id: str = Field(pattern=r"^M-\d{3}$")
    category: str = Field(min_length=1)
    statement: str = Field(min_length=1)
    search_keywords: list[str] = Field(min_length=1)


class ResearchRecord(ContractModel):
    """A normalized, scientifically traceable research record."""

    stable_source_id: str = Field(min_length=1)
    myth_id: str = Field(pattern=r"^M-\d{3}$")
    article_title: str = Field(min_length=1)
    authors: list[str] = Field(default_factory=list)
    publication_year: int | None = None
    doi: str | None = None
    pmid: str | None = None
    source_url: str | None = None
    abstract_or_excerpt: str | None = None
    findings: str = Field(min_length=1)
    limitations: str | None = None
    evidence_type: str | None = None
    relevant_age_group: str = Field(min_length=1)
    retrieval_date: date | None = None

    @field_validator("doi", "pmid", "source_url", mode="before")
    @classmethod
    def normalize_source_locator(cls, value: Any) -> Any:
        """Trim locator values and treat whitespace-only values as missing."""
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value

    @model_validator(mode="after")
    def require_traceable_source(self) -> "ResearchRecord":
        """Require at least one stable external source locator."""
        if not any((self.doi, self.pmid, self.source_url)):
            raise ValueError(
                "At least one of doi, pmid, or source_url is required"
            )
        return self


class EvidenceStatus(StrEnum):
    """Allowed evidence assessment categories."""

    SUPPORTED = "supported"
    PARTIALLY_SUPPORTED = "partially_supported"
    NOT_SUPPORTED = "not_supported"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"


class EvidenceAssessment(ContractModel):
    """A structured assessment of evidence for one parenting myth."""

    category: EvidenceStatus
    summary: str = Field(min_length=1)
    source_ids: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    applicable_age_group: str = Field(min_length=1)
    evidence_sufficient: bool


class ContentBrief(ContractModel):
    """Structured input for Instagram post generation."""

    myth_id: str = Field(pattern=r"^M-\d{3}$")
    myth_statement: str = Field(min_length=1)
    target_audience: str = Field(min_length=1)
    applicable_age_group: str = Field(min_length=1)
    evidence_assessment: EvidenceAssessment
    scientific_findings: list[str] = Field(min_length=1)
    research_limitations: list[str] = Field(default_factory=list)
    source_ids: list[str] = Field(default_factory=list)
    suggested_content_angle: str = Field(min_length=1)
    practice_perspective: str = Field(min_length=1)


class InstagramPostDraft(ContractModel):
    """A generated post that remains a draft pending human review."""

    headline: str = Field(min_length=1)
    caption: str = Field(min_length=1)
    hashtags: list[str] = Field(default_factory=list)
    source_ids: list[str] = Field(default_factory=list)
    status: Literal["draft"] = "draft"
    generated_at: datetime | None = None
