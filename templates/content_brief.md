# Content Brief Generation

Prepare a structured content brief for the selected parenting myth.

## Selected Myth
- **Myth ID:** {{myth_id}}
- **Myth statement:** {{myth_statement}}

## Intended Audience
{{target_audience}}

Use the brand context to describe the audience and the practice perspective.
Keep the intended audience distinct from the narrower age group directly
supported by the research.

## Brand Context
{{brand_context}}

## Curated Research Records
Use only these records. Do not add outside knowledge, findings, or citations.
{{research_records}}

## Required Output
Return a single JSON object accepted by the project's `ContentBrief` schema,
with exactly these fields:

- `myth_id`: the selected myth ID above.
- `myth_statement`: the selected myth statement above.
- `target_audience`: parents and caregivers, informed by the brand context.
- `applicable_age_group`: copy the relevant age-group wording from at least
  one research record that you cite. Do not broaden or combine age groups
  beyond what a cited record states.
- `evidence_assessment`: an object with `category` (`supported`,
  `partially_supported`, `not_supported`, or `insufficient_evidence`), a
  concise `summary`, `source_ids`, `limitations`, `applicable_age_group`, and
  `evidence_sufficient`.
- `scientific_findings`: a list of concise findings grounded in the records.
- `research_limitations`: a list of relevant research limitations.
- `source_ids`: stable source IDs copied exactly from the supplied records.
- `suggested_content_angle`: a nuanced, non-sensational angle that does not
  assume the myth is false.
- `practice_perspective`: a perspective supported by the brand context and
  consistent with its professional boundaries.

Use the same applicable age group in the brief and evidence assessment.
Every source ID in the evidence assessment must also appear in `source_ids`.
If the evidence is insufficient, return an assessment with
`evidence_sufficient` set to `false` and category `insufficient_evidence`; the
application will stop and will not use the brief.

Return JSON only. Do not include Markdown fences or extra fields.
