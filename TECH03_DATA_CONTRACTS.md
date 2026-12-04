# TECH-03 Data Contracts

TECH-03 defines the shared structural contracts used by the research,
brief-generation, and Instagram-draft components.

## Models

The Pydantic v2 models are implemented in `src/schemas.py`:

- `MythDefinition`
- `ResearchRecord`
- `EvidenceAssessment`
- `ContentBrief`
- `InstagramPostDraft`

`ResearchRecord` allows missing optional metadata but requires a relevant age
group and at least one nonblank `doi`, `pmid`, or `source_url` for scientific
traceability. Whitespace-only locators are treated as missing.
`stable_source_id` is the canonical citation identifier passed
into briefs and post drafts. `EvidenceAssessment` also requires the applicable
age group used by the assessment.

Generated posts use the structural status `draft`. Caption length, disclaimer,
hashtag count, scientific accuracy, and brand alignment are validated outside
TECH-03 by the content-generation layer.

## Shared interfaces

Typed callable protocols are in `src/contracts.py`:

- Load research records as `list[ResearchRecord]`.
- Load a predefined myth as `MythDefinition`.
- Build a `ContentBrief` from a myth, research records, and brand context.
- Build an `InstagramPostDraft` from a brief and brand context.

Implementations must return these normalized models rather than raw API or LLM
dictionaries. Europe PMC handling and Markdown parsing are outside this scope.

## Testing

`tests/test_schemas.py` covers valid models, required age applicability,
optional metadata, blank-locator rejection, identifier and status validation,
missing required fields, unexpected fields, draft status, and JSON
round-tripping.
