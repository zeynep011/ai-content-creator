# Project Requirements

## 1. Project Summary

- **Project name:** Parenting Psychology Myth Buster
- **Team members:** Yasaman, Momina, Zeinap
- **Client:** Fictional child psychology practice.
- **Target users:** Child psychology professionals and parenting content creators.
- **Target audience:** Parents and caregivers of children aged 3–12.

- **Problem we are solving:**
  Parents encounter contradictory parenting advice and struggle to
  distinguish popular beliefs from scientific evidence. Psychology
  professionals spend significant time researching, creating and
  reviewing credible educational content.

- **Project goal:**
  Develop an AI-powered content creation workflow that combines
  approved company documents, scientific research and reusable
  prompt templates to generate credible, distinctive, evidence-based
  and brand-aligned Instagram posts addressing common parenting myths.

- **Business value:**
  - Reduce manual research and content creation time.
  - Reinforce professional credibility.
  - Maintain brand consistency.
  - Build audience trust.
  - Attract potential clients.
  - Avoid generic and low-quality AI-generated content.

### Success Criteria

- Successfully process both Markdown knowledge bases.
- Generate a structured content brief and Instagram post.
- Provide traceable scientific references.
- Demonstrate a functional document-to-content generation pipeline.
- Demonstrate meaningful differentiation from generic ChatGPT.
- Demonstrate the five simplified pipeline stages, including
  on-demand Europe PMC retrieval and feedback-based refinement
  as the intended MVP extension.
- Meet mandatory acceptance criteria and human review requirements.


## 2. Scope

### Must Have

- [ ] One fictional child psychology practice.
- [ ] One validated predefined parenting myth for the initial prototype.
- [ ] One English Instagram post as the sole content format. The MVP produces a text draft for one post; image and carousel generation are out of scope.
- [ ] Simple command-line interface (CLI).

- [ ] **Primary Knowledge Base:**
  Create company-specific Markdown documents containing:
  - Brand identity and guidelines.
  - Tone of voice and editorial principles.
  - Psychological services and professional expertise.
  - Therapeutic methodology and parenting philosophy.
  - Approved or illustrative content examples.
  - Business objectives and content strategy.
  - Company-specific terminology and messaging.

- [ ] **Secondary Research Layer:**
  Create Markdown documents containing:
  - Scientific research relevant to predefined parenting myths.
  - Scientific publication titles and authors.
  - Publication dates.
  - DOI, PMID or source links.
  - Available abstracts or authorised research excerpts.
  - Research findings and limitations.
  - Age applicability and evidence type.
  - Stable scientific source IDs.

- [ ] **Document Processing:**
  Read, parse and validate Markdown documents from both
  knowledge bases.

- [ ] **LLM API Integration:**
  Integrate OpenAI API using credentials configured through
  environment variables.

- [ ] **Prompt Engineering Templates:**
  Create three reusable prompt templates:
  - Content brief and myth analysis.
  - Instagram post text generation.
  - Content quality review.

- [ ] **Content Generation:**
  Generate a structured content brief and Instagram post
  using both knowledge bases.

- [ ] **Scientific Credibility:**
  Validate source references, acknowledge research limitations
  and stop content generation when evidence is insufficient.

- [ ] **Uniqueness Demonstration:**
  Compare generic ChatGPT-generated content with content
  generated using customised knowledge bases and prompt templates.

- [ ] **Basic Pipeline:**
  Implement a functional document-to-content generation workflow.

- [ ] **Human Review:**
  Include human verification of scientific accuracy,
  brand consistency and content quality.

- [ ] **Testing:**
  Implement unit tests, integration tests and content
  evaluation.

- [ ] **Specs-Driven Development:**
  Maintain PROJECT_REQUIREMENTS.md, functional requirements,
  acceptance criteria, Kanban cards, prompt tracking,
  change log and project documentation.


### Should Have

The following features represent the intended MVP extension
after the initial prototype is functional.

- [ ] Integrate Europe PMC API for on-demand scientific
  research retrieval.

- [ ] Retrieve and refresh scientific evidence while preserving
  source metadata.

- [ ] Implement the Monitor stage.

- [ ] Implement the Iterate stage using human feedback.

- [ ] Demonstrate one feedback-based content regeneration.

- [ ] Complete the full pipeline:

  Document → Monitor → Brief → Publish → Iterate

- [ ] Expand from one validated parenting myth to all three
  predefined myths.

Europe PMC feasibility should be tested early.

If automated research retrieval is not feasible, curated
manual research may be used as a contingency following
a documented team decision.


### Could Have

- [ ] Create a simple Gradio user interface.
- [ ] Add an optional interactive CLI menu and local HTML draft preview on top
  of the existing MVP CLI. The extension must preserve the existing pipeline,
  evidence gates and draft-only workflow.
- [ ] Allow users to enter custom parenting myths if
  evidence relevance and sufficiency can be controlled.


### Out of Scope

- NewsAPI integration.
- Crossref integration.
- Multiple LLM providers.
- Multiple content formats.
- Instagram carousel and image generation.
- Automated public publication.
- Continuous news and trend monitoring.
- Retrieval-Augmented Generation (RAG).
- Vector databases and embeddings.
- Model fine-tuning.
- Automated quality-scoring dashboards.
- Advanced automated API cost tracking.
- Processing confidential patient or client information.
- Personalised psychological diagnosis or treatment.


### Predefined Parenting Myths

The application will investigate the following three
predefined parenting myths for parents and caregivers
of children aged 3–12.

| ID | Category | Parenting Myth |
|----|----------|----------------|
| M-001 | Praise and Motivation | Praising children for being smart makes them more motivated to learn. |
| M-002 | Discipline and Behaviour | Spanking reduces children's behavioural problems. |
| M-003 | Emotional Development | Helping children understand their emotions makes behavioural problems worse. |

### Scientific Research Keywords

| Myth ID | Europe PMC Search Keywords |
|---------|---------------------------|
| M-001 | Intelligence praise, effort praise, child motivation |
| M-002 | Spanking, child behavioural outcomes, corporal punishment |
| M-003 | Emotion socialization, parenting interventions, child behavioural adjustment |

The first myth will be selected based on scientific evidence
availability and relevance.

The application must not assume that every parenting myth
is necessarily false.

Scientific conclusions must not be predefined or hardcoded.

Research findings must be relevant to the specific age group
being discussed within the target audience of ages 3–12. Do not
generalise findings beyond the population studied.


### Primary Knowledge Base

The Primary Knowledge Base represents the identity, expertise,
editorial guidelines and business objectives of the fictional
child psychology practice.

| File | Required Content |
|------|------------------|
| brand_guidelines.md | Brand identity, mission, values, target audience, tone of voice, editorial principles, business objectives, terminology and proposed visual identity. |
| product_specs.md | Fictional psychological services, professional expertise, therapeutic philosophy, parenting methodology and professional boundaries. |
| past_content/ | At least one team-approved reference Instagram caption demonstrating the desired writing style and content structure. Factual research claims must have traceable sources; unsupported examples must be clearly labelled as hypothetical. |

The primary knowledge base must distinguish illustrative
examples from actual historical content.

Do not fabricate professional credentials, testimonials
or historical content performance.


### Secondary Research Layer

The Secondary Research Layer contains external scientific
evidence relevant to the selected parenting myths.

The main research document is:

- research.md

Each scientific research record should contain:

- Stable source ID.
- Parenting myth ID.
- Article title.
- Authors, where available.
- Publication year, where available.
- DOI, PMID or source URL.
- Available abstract or authorised excerpt.
- Research findings.
- Research limitations, where known.
- Evidence type, where known.
- Relevant age group.
- Retrieval date.

Predefined myth configurations and search keywords must
be stored separately from research records. The source of
truth for these settings is `config/predefined_myths.json`.

Refreshing scientific research must not overwrite
predefined myth configurations. Research records are keyed
by stable source ID; refreshes update available source
metadata while retaining curated findings, limitations,
evidence type and age-applicability notes. New API records
remain marked for human review until curated.

External parenting trends and parental concerns may
inform topic selection but must not be treated as
scientific evidence.


### Editorial Principles

The application must follow the six editorial principles
defined for the project.

1. **Myth-busting:**
   Examine common parenting beliefs without assuming
   they are false.

2. **Storytelling:**
   Introduce research through relatable and scientifically
   consistent parenting scenarios.

3. **Scientific credibility:**
   Include traceable scientific findings, references
   and research limitations.

4. **Distinctive perspective:**
   Reflect the fictional practice's approved parenting
   philosophy and professional approach.

5. **Natural voice:**
   Communicate like a psychology professional addressing
   parents rather than an AI summarising research.

6. **Avoiding AI slop:**
   Avoid generic introductions, repetitive structures,
   unnecessary filler, superficial reassurance and
   vague scientific claims.


### Hivemind Strategies

- **Human in the loop:**
  Include manual review, feedback, refinement and approval.

- **Style variation:**
  Vary tone, structure and storytelling approaches within
  the Instagram post format.

- **Contextual placement:**
  Include the practice's parenting philosophy and relevant
  scientific evidence from both knowledge bases.

- **Iterative prompt engineering:**
  Test and refine prompts, document improvements and
  compare results with generic ChatGPT.


### Instagram Post Output Requirements

Each generated Instagram post should include:

- Engaging headline.
- Introduction to the parenting myth.
- Relatable parenting scenario.
- Scientific explanation.
- Age-specific considerations.
- Practical takeaway for parents.
- Relevant research limitations.
- Traceable scientific references.
- Educational disclaimer.
- Three to five relevant hashtags.

**Language:** English.

**Target audience:** Parents and caregivers of children aged 3–12.
The specific ages addressed in each post must be validated against
the selected evidence.

**Proposed maximum length:** 2,200 characters for the post text,
including headline, caption, disclaimer and hashtags.

Full scientific reference metadata may be stored alongside
the draft if it cannot fit within the caption.

Every Instagram caption must include the following disclaimer:

"This content is educational and does not constitute clinical advice."

Generated Instagram posts must remain drafts pending
human review.

Image generation, carousel creation and automated
Instagram publication are not included in the MVP.


## 3. Functional Requirements

Core = Initial prototype and mandatory functionality.

Target = Intended MVP extension after the core is functional.

A and B represent provisional development workstreams.
Named responsibilities must be agreed by the team.

| ID | Requirement | Acceptance Criteria | Trello Card |
|----|-------------|---------------------|-------------|
| FR-01 | Primary Knowledge Base - Core | Brand guidelines, product specifications and at least one approved reference caption are available. All six editorial principles and required brand fields are included. | TODO |
| FR-02 | Research Feasibility - Core | 1) Europe PMC API successfully returns a parseable response. 2) At least one predefined myth has relevant scientific evidence. 3) Source metadata, findings, limitations and applicability to children aged 3-12 are documented. 4) Evidence assessment and feasibility decision are documented, including any evidence gaps. 5) Prompt tracking and peer review follow the shared Definition of Done. | TODO |
| FR-03 | Research API Wrapper - Target | Europe PMC retrieves abstracts and citation metadata. Missing identifiers are skipped, missing fields are retained safely, timeouts and API errors are handled, and mocked success/failure tests pass. | Review / Testing |
| FR-04 | Secondary Knowledge Base - Core | Curated scientific evidence is saved in `knowledge_base/secondary/research.md` with required citation and evidence metadata. Stable-ID refreshes retain existing metadata and curated notes, keep myth configuration in `config/predefined_myths.json`, and never write to that configuration. New API records are marked for human review. Fixture-based and mocked tests cover insert, refresh, metadata preservation and configuration immutability. | Review / Testing |
| FR-05 | Document Processor - Core | Markdown documents from both knowledge bases are successfully loaded and parsed. Missing, empty or unreadable files produce clear errors. | TODO |
| FR-06 | LLM Integration - Core | 1) Configured OpenAI credentials produce a non-empty text response in a manual smoke test, while unit tests use a mocked client. 2) Mocked authentication, timeout/rate-limit and API failures raise clear application errors without exposing credentials. 3) Empty or malformed provider responses are rejected with a clear application error. | TODO |
| FR-07 | Monitor - Target | Relevant research is retrieved or refreshed on demand. Insufficient evidence is identified and generation stops when necessary. Verification is documented in the completed pipeline run. | Review / Testing |
| FR-08 | Brief Generation - Core | 1) A validated `ContentBrief` includes the selected myth, audience, age applicability, evidence assessment, findings, limitations, source IDs, content angle and practice perspective. 2) The brief and assessment cite only supplied research records for the selected myth, and assessment source IDs also appear in the brief. 3) The brief and assessment preserve relevant age context from the supplied evidence when applicable; age wording need not match a cited record verbatim. Broader unsupported age claims remain prohibited and are subject to QA-01 human scientific review. 4) Generation stops with a clear error when no records match the myth or the evidence category is `insufficient_evidence` because the supplied research cannot support a responsible draft. Limited or partially supported evidence may proceed when its limitations and uncertainty are preserved. 5) Mocked tests cover successful generation, input filtering, invalid JSON/schema, unknown source IDs, differently worded age context, category-derived sufficiency and insufficient evidence. | TODO |
| FR-09 | Prompt Templates - Core | 1) `content_brief.md`, `caption_generation.md`, and `quality_review.md` render with the existing template loader; the brief template remains compatible with FR-08. 2) Templates provide clear developer-authored instructions and labeled sections for relevant brand context, research, and user requests when supplied; no pipeline or data-contract changes are required. 3) The caption template covers all six editorial principles, style variation, evidence and age limits, professional safety, the exact disclaimer, three to five relevant hashtags, and the 2,200-character limit. 4) The review template checks those requirements and compares against an approved editorial reference when supplied; the hypothetical caption is style-only, and the review remains advisory for human reviewers. | TODO |
| FR-10 | Instagram Post Generation - Core | 1) Generate and save one readable English Instagram post draft containing a headline, caption and hashtags; retain source IDs and scientific reference metadata for internal traceability. 2) The publishable Instagram post must not exceed 2,200 characters; internal source IDs and scientific reference metadata are excluded from the character count. 3) The generated caption must contain the required disclaimer defined in the product requirements. 4) Include three to five correctly formatted hashtags; relevance and brand alignment are subject to human review. 5) Validate that all citation IDs correspond to supplied research records and are supported by the validated content brief. 6) Save the generated draft only if all required automated validations pass. 7) Reject a directly supplied `ContentBrief` before calling the model when its evidence assessment category is `insufficient_evidence`; limited or partially supported evidence may proceed when it supports a responsible cautious draft. | Review / Testing |
| FR-11 | Iterate - Target | At least one feedback-based content regeneration is demonstrated. Evidence accuracy and brand alignment are rechecked. Verification is documented in the completed pipeline run. | Review / Testing |
| FR-12 | Pipeline Integration - Core / Target | Core: `python -m src.main --myth-id <ID>` loads the validated knowledge bases, predefined myth and curated research, builds a validated brief, generates a validated Instagram draft and saves it for review. Missing or insufficient matching evidence stops before caption generation and draft saving. The draft remains unpublished. Target: the demonstrated workflow also runs Monitor and feedback-based Iterate, rechecking evidence and brand requirements. | Core and target workflow implemented and documented; final submission evidence remains separate |
| FR-13 | Interactive Menu and Review Preview - MVP Extension | 1) `python -m src.interactive_menu` displays the predefined myths and accepts a numeric selection. 2) The selected number maps only to an ID from `config/predefined_myths.json`. 3) The menu delegates generation to the existing CLI path and does not bypass evidence validation, draft validation or unpublished status. 4) A successful run creates a local HTML preview without changing the saved text draft or calling the LLM again. 5) The preview uses the approved brand colours and displays the headline, caption, disclaimer and hashtags. 6) A separate reviewer-only section displays matched source metadata, relevant age group and curated research limitations; it is clearly excluded from the Instagram card. 7) Invalid selection, missing research metadata or preview errors produce understandable messages without changing MVP outputs. 8) Existing tests and focused menu/preview tests pass. | Review / Testing; approved PR #19 merged into `main` |
| QA-01 | Scientific Credibility | Human reviewers verify substantive scientific claims, sources, limitations and age applicability. No fabricated references or unsupported claims remain. | TODO |
| QA-02 | Uniqueness Testing | Generic and customised Instagram posts are compared using the same myth, audience and content format. Meaningful differentiation is documented. | Review / Testing — provisional evaluation recorded; human and peer decision pending |
| QA-03 | Technical Testing | Relevant unit and integration tests pass. Each team member can run the application successfully. | TODO |


### Application Workflow

#### Stage 1: Document

- Load primary knowledge base Markdown documents.
- Load secondary knowledge base research documents.
- Validate required files.
- Distinguish approved company information from
  external scientific evidence.

#### Stage 2: Monitor

- Select a predefined parenting myth.
- Retrieve relevant scientific research through Europe PMC.
- Validate scientific evidence and age applicability.
- Preserve citation metadata.
- Store relevant research in the secondary knowledge base.
- Stop content generation if evidence is insufficient.

Approved curated research may be used as a contingency
following a documented team decision.

#### Stage 3: Brief

Generate a structured content brief containing:

- Selected parenting myth.
- Target audience and applicable age group.
- Evidence assessment.
- Scientific findings.
- Research limitations.
- Scientific source IDs.
- Suggested content angle.
- Practice-specific parenting perspective.

#### Stage 4: Publish

- Generate an Instagram headline and caption.
- Include relatable storytelling.
- Include relevant scientific findings.
- Include practical takeaways.
- Include traceable scientific references.
- Include the required disclaimer.
- Generate three to five relevant hashtags.
- Validate the Instagram post requirements.
- Save the generated content as a draft.

Publish refers to preparing content for human review,
not automatically posting it on Instagram.

#### Stage 5: Iterate

- Collect human feedback.
- Regenerate or refine the Instagram post.
- Recheck scientific claims and references.
- Recheck brand alignment.
- Preserve relevant research limitations.


### FR-02 M-001 Research Feasibility Record

**Search configuration:** M-001 was narrowed to person, ability, intelligence,
trait, process and effort praise, combined with motivation, persistence and
child-development terms using Boolean operators. The feasibility script requests
Europe PMC JSON with full metadata and uses the service's default relevance
ranking. The script is limited to M-001 for this card.

**Candidate evidence for human verification:**

- Mueller, C. M., and Dweck, C. S. (1998), *Praise for intelligence can undermine
  children's motivation and performance*. Journal of Personality and Social
  Psychology, 75(1), 33-52. PMID 9686450; DOI 10.1037/0022-3514.75.1.33.
  The abstract reports six studies in which fifth graders praised for
  intelligence, compared with effort praise, showed more performance-goal focus
  and less persistence, enjoyment and performance after failure. This is
  experimental evidence about a specific school-age group and task context; it
  does not establish that all intelligence praise is harmful for all children.

- Pomerantz, E. M., and Kempner, S. G. (2013), *Mothers' daily person and process
  praise: implications for children's theory of intelligence and motivation*.
  Developmental Psychology, 49(11), 2040-2046. PMID 23398552; DOI
  10.1037/a0031840. The abstract reports a two-wave study of 120 children with
  a mean age of 10.23 years; more reported person praise predicted a more fixed
  theory of intelligence and challenge avoidance, while process praise was not
  predictive in that analysis. This is longitudinal predictive evidence, not a
  randomized causal test, and its mean age does not cover the full 3-12 range.

- Gunderson, E. A., Sorhagen, N. S., Gripshover, S. J., Dweck, C. S.,
  Goldin-Meadow, S., and Levine, S. C. (2018; published online 2017), *Parent praise to toddlers predicts
  fourth grade academic achievement via children's incremental mindsets*.
  Developmental Psychology, 54(3), 397-409. PMCID PMC5826820; PMID 29172567;
  DOI 10.1037/dev0000444. The abstract reports a naturalistic longitudinal
  study in which process praise observed at ages 1-3 was associated with later
  incremental motivational frameworks and fourth-grade achievement. The study
  does not directly test whether intelligence praise causes motivation, uses a
  small complete-case sample, and includes possible unmeasured confounding.

**Provisional assessment:** Relevant evidence exists for M-001, but the evidence
is context-dependent across praise type, age, setting and study design. The
appropriate provisional assessment is **partially supported with evidence gaps**;
the broad claim that praising children for being smart makes them more motivated
to learn is not supported as a universal conclusion.

**Approved FR-02 acceptance-criteria review:**

1. **Europe PMC parseable response — Met.** The verified local run used Europe
   PMC API version 6.9 and returned parseable JSON with `hitCount: 1`, PMID
   `9686450`, source `MED`, authors Mueller CM and Dweck CS, and publication
   year 1998.
2. **Relevant evidence — Provisionally met.** The documented candidate records
   address person/intelligence praise, process praise, motivation, persistence
   and related developmental outcomes. Direct matching of each record to the
   local API response remains a human-review step.
3. **Metadata, findings, limitations and applicability — Partially met.** The
   record documents citation metadata, abstract-level findings, study limits and
   age-12 applicability considerations. Source-by-source verification against
   the retrieved response and coverage of the full 3-12 range remain pending.
4. **Evidence assessment and feasibility decision — Met provisionally.** The
   assessment is “partially supported with evidence gaps”; the decision is that
   continued human-reviewed curation is feasible, but a publishable draft and
   universal claim are not yet justified.
5. **Prompt tracking and peer review — Prompt tracking updated; peer review
   pending.** The work remains subject to review by the other team member under
   the shared Definition of Done.

**Feasibility decision:** M-001 is feasible for continued human-reviewed
research curation. It is not yet sufficient for a publishable content draft or
for generalising findings across all children aged 3-12. The user-confirmed local
API run resolves the earlier connectivity/test-result gap; direct response
matching and peer review are still required before FR-02 is approved.

**Remaining evidence gaps:** direct source-record matching against the local
response, study-specific age applicability across preschool and school-age
children, and human verification of findings, limitations and evidence type.


### Evidence Assessment

The application should assess the selected parenting myth
based on available scientific evidence.

Suggested assessment categories:

- Supported.
- Partially supported.
- Not supported.
- Insufficient evidence.

The application must not force a scientific conclusion.

If relevant evidence is insufficient, content generation
must stop and explain the evidence gap.


### Uniqueness Evaluation

Compare the customised application output with generic
ChatGPT output using:

- The same parenting myth.
- The same target audience and applicable age group.
- The same Instagram post format.
- Comparable content length.
- The same LLM model where possible.

Both prompts and generated outputs must be saved
for comparison.

| Evaluation Criterion | Description |
|----------------------|-------------|
| Specificity | Content provides meaningful and topic-specific information rather than generic advice. |
| Storytelling | Content includes relatable and scientifically consistent parenting scenarios. |
| Brand Voice | Content reflects the fictional psychology practice's tone, philosophy and terminology. |
| Evidence Fidelity and Nuance | Scientific claims accurately reflect the available evidence, limitations and age applicability. |

Proposed scoring system:

- 0 = Not met.
- 1 = Partially met.
- 2 = Met.

Proposed success threshold:

- The customised output exceeds the generic output's
  total score.
- Evidence fidelity receives a score of 2.
- No scientific or safety violations are present.

All six editorial principles and four Hivemind strategies
must also be explicitly reviewed and documented.

The scoring threshold is subject to team approval.

AI-generated evaluations may support the assessment,
but human reviewers make the final decision.

### QA-02 Evaluation Record — M-001 (2026-12-05)

The controlled comparison artifacts are stored under
`docs/qa02/runs/m001_20261205T163341Z/`. Three generic/customised pairs used
the same myth, target audience, applicable age group, model, Instagram format
and approximate length. The customised outputs scored higher than the generic
baselines in all three comparisons and included traceable source IDs, age
context and Growing Minds Psychology framing.

The evaluation remains provisional and is not an acceptance decision. The
customised outputs received evidence-fidelity scores of 1/2 in all three
comparisons because they overstate benefits of effort praise and phrase some
observational findings too causally. The outputs also repeat the illustrative
reference's puzzle scenario, and comparison C does not follow its requested
parent-mistake angle. Human scientific review, editorial review and peer
review must resolve these issues before QA-02 can move to Done.

**Review handoff:** The reviewer should verify the saved prompts and outputs,
confirm the scores and claim audit, assess scientific and safety concerns, and
record the reviewer names and final decision in
`docs/qa02/runs/m001_20261205T163341Z/qa02_scoring_template.md`. The card
owner must not mark QA-02 Done; the reviewing team member moves it to Done
only after the acceptance criteria are verified.


### MVP Acceptance Criteria

- [x] Primary Knowledge Base documents are created and approved.
- [x] Secondary Knowledge Base contains traceable research.
- [x] Evidence is validated for at least one predefined myth.
- [x] Both Markdown knowledge bases can be loaded successfully.
- [x] OpenAI API integration works.
- [x] Three reusable prompt templates are functional.
- [x] A structured content brief is generated.
- [x] A brand-aligned Instagram post is generated.
- [x] Scientific references are traceable to supplied sources.
- [x] Research limitations and age applicability are considered.
- [x] Insufficient evidence stops content generation.
- [x] Instagram post requirements are validated.
- [x] Generic and customised outputs are compared.
- [x] Human review is completed.
- [x] Unit and integration tests pass.
- [x] Secrets are excluded from version control.
- [ ] Project documentation and Trello cards are maintained.

### Target MVP Acceptance Criteria

- [x] Europe PMC retrieves relevant scientific evidence.
- [x] Research metadata is preserved.
- [x] The Monitor stage retrieves or refreshes evidence.
- [x] The Iterate stage generates a feedback-based revision.
- [x] All five simplified pipeline stages run successfully.
- [ ] Additional predefined myths are supported after
  evidence validation.


## 4. Non-Functional Requirements

### Reliability

- Handle missing, invalid or empty Markdown documents.
- Validate application inputs.
- Handle missing API credentials.
- Handle API failures, timeouts and rate limits.
- Use bounded retries where appropriate.
- Handle missing scientific research metadata.
- Reject invalid LLM outputs.
- Stop content generation when evidence is insufficient.
- Prevent fabricated scientific references.
- Avoid unsupported psychological claims.
- Prevent automatic public publication.

### Privacy and API-Key Handling

- Store API credentials in environment variables.
- Use a local .env file.
- Exclude .env from version control using .gitignore.
- Provide a .env.example file without actual credentials.
- Do not expose API credentials in prompts or logs.
- Do not process confidential patient information.
- Use authorised and appropriately licensed research material.

### Maintainability

- Organise the application into separate Python modules.
- Use reusable functions and API wrappers.
- Use reusable Markdown prompt templates.
- Maintain editable Markdown knowledge bases.
- Document and pin dependencies in requirements.txt.
- Maintain shared data contracts and interfaces.
- Use GitHub for version control.
- Maintain project documentation and prompt versions.
- Avoid unnecessary dependencies and technical complexity.

### Usability

- Provide clear application setup instructions.
- Provide a simple command-line interface.
- Allow users to select a predefined parenting myth.
- Display understandable error messages.
- Generate structured and readable Instagram posts.
- Save generated outputs in an accessible format.

### Content Quality and Ethics

- Use an empathetic, professional and non-judgmental tone.
- Distinguish scientific evidence from popular beliefs.
- Consider children's developmental stages.
- Acknowledge scientific uncertainty.
- Avoid one-size-fits-all parenting advice.
- Avoid fabricated credentials or scientific references.
- Distinguish illustrative scenarios from actual cases.
- Do not provide personalised psychological diagnosis.
- Do not provide individual treatment recommendations.
- Require human verification of generated content.
- Require qualified professional approval before any
  real public publication.


### Risk Management

| Risk | Required Handling |
|------|-------------------|
| Temporary API failure or rate limits | Use bounded retries and provide clear error messages. |
| Missing credentials or documents | Identify the issue and stop execution when necessary. |
| Invalid user input | Validate input and request a valid selection. |
| Insufficient scientific evidence | Stop content generation and explain the evidence gap. |
| Fabricated or invalid references | Reject unsupported references and require human verification. |
| Age-inappropriate scientific claims | Verify the research population and applicability to the relevant ages within the 3–12 target audience. |
| Invalid LLM output | Attempt bounded correction and reject output if still invalid. |
| Generic AI-generated content | Test differentiation early and refine prompts. |
| Copyright and privacy | Use authorised material and exclude confidential information. |
| Scope creep | Prioritise mandatory features and defer optional features. |
| API costs | Minimise unnecessary API calls and document usage. |


## 5. Kanban / Project Management

- **Board name:** [Cohort code] - Project 2 - Team [name]
- **Board link:** [Kanban board](https://trello.com/b/YEV7zFYL/kanban-ac)
- **Workflow columns:** Backlog → Ready → In Progress → Review / Testing → Done
- **WIP limit:** Maximum two active cards across the team.

### Column Rules

- **Backlog:** Tasks not yet prioritised for implementation.
- **Ready:** Tasks with defined requirements, dependencies
  and acceptance criteria.
- **In Progress:** Tasks actively being implemented.
- **Review / Testing:** Tasks awaiting peer review or testing.
- **Done:** Tasks meeting all acceptance criteria and
  Definition of Done.


### Project Management and Technical Work Packages

| ID | Work Package | Owner | Acceptance Criteria | Dependencies |
|----|--------------|-------|---------------------|--------------|
| PM-01 | MVP Scope | Team | Scope, audience, first myth, brand philosophy and acceptance thresholds are agreed. | None |
| PM-02 | Documentation and Submission | Team | README, requirements, logs, Kanban evidence, demo and presentation are maintained. | Ongoing |
| TECH-01 | Development Setup | A then Team | GitHub, local repositories, Python environment, API credentials and VS Code agent configuration are documented and functional. | None |
| TECH-02 | Technical Standards | A | AGENTS.md, coding conventions, repository structure, API wrappers and testing framework are established. | TECH-01 |
| TECH-03 | Data Contracts | A with B | Pydantic v2 models exist for research records, evidence assessments, content briefs and Instagram post drafts; valid fixtures instantiate successfully; invalid identifiers, evidence statuses, missing required fields and untraceable research records are rejected; optional research metadata is accepted; research records require at least one DOI, PMID or source URL; post status defaults to and only permits `draft`; models round-trip through JSON; shared interfaces return the agreed model types; automated TECH-03 tests pass; peer approval is recorded. | TECH-02, FR-02 |


### Functional Work Packages and Dependencies

| ID | Work Package | Owner | Dependencies |
|----|--------------|-------|--------------|
| FR-01 | Primary Knowledge Base | B | PM-01 |
| FR-02 | Research Feasibility | B | PM-01 |
| FR-03 | Research API Wrapper | A | FR-02, TECH-03 |
| FR-04 | Secondary Knowledge Base | A | FR-02; FR-03 for live refresh |
| FR-05 | Document Processor | A | FR-01, FR-04 |
| FR-06 | LLM Integration | B | TECH-01, TECH-02, TECH-03 |
| FR-07 | Monitor | A | FR-03, FR-04, FR-05 |
| FR-08 | Brief Generation | B | FR-05, FR-06, TECH-03 |
| FR-09 | Prompt Templates | B | FR-01, FR-06 |
| FR-10 | Instagram Post Generation | B | FR-08, FR-09 |
| FR-11 | Iterate | B | FR-10 |
| FR-12 | Pipeline Integration | Team | Core: FR-01, FR-02, FR-04, FR-05, FR-06, FR-08, FR-09, FR-10; Target: FR-03, FR-07, FR-11 |
| QA-01 | Scientific Credibility | A | FR-12 |
| QA-02 | Uniqueness Testing | B | FR-12 |
| QA-03 | Technical Testing | Team | FR-12 |


### Proposed Repository Ownership

| Workstream | Files and Responsibilities |
|------------|----------------------------|
| A | src/document_processor.py, src/knowledge_base.py, main.py, secondary knowledge base and scientific research integration. |
| B | src/llm_integration.py, src/prompt_templates.py, src/content_pipeline.py, primary knowledge base and templates/. |
| Shared | src/schemas.py if approved, tests/, config/vscode_agent.json, AGENTS.md, requirements.txt, README.md, PROJECT_REQUIREMENTS.md, .gitignore and .env.example. |

Actual repository structure and named responsibilities
must be agreed before parallel development.

Pydantic may be used for shared data validation if
approved by the team.


### Definition of Done

- [ ] Implementation is complete.
- [ ] Functional acceptance criteria are met.
- [ ] Relevant tests pass.
- [ ] Peer review is complete.
- [ ] No API credentials or confidential information are exposed.
- [ ] Code is committed to GitHub.
- [ ] Pull requests are reviewed before merging.
- [ ] Relevant documentation is updated.
- [ ] Corresponding Trello cards are updated.
- [ ] Meaningful AI coding-agent prompts are documented.
- [ ] Scope changes are recorded.


### Review Cadence

- Review the Trello board at the beginning of each
  development session.
- Review priorities at integration checkpoints.
- Assign responsibilities and identify blockers.
- Maintain the agreed WIP limit.
- Link Trello cards to functional requirement IDs.
- Review dependencies before starting new tasks.
- Record approved changes to project scope.

All team members will work on one shared Trello board.


### Delivery Sequence

#### Phase 1: Foundation

- Approve project scope and predefined myths.
- Confirm target audience and Instagram post requirements.
- Create Trello cards.
- Capture the initial planning screenshot.
- Test scientific research and Europe PMC feasibility.
- Establish the technical foundation.
- Approve shared data contracts and interfaces.

#### Phase 2: Core Development

- Create both knowledge bases.
- Implement Markdown document processing.
- Integrate OpenAI API.
- Create reusable prompt templates.
- Generate the initial content brief and Instagram post.
- Implement scientific and technical validation.
- Capture the midpoint Kanban screenshot.

#### Phase 3: Target MVP Extension

- Implement live Europe PMC research retrieval.
- Implement Monitor.
- Implement Iterate.
- Integrate all five simplified pipeline stages.
- Expand to additional predefined myths if feasible.

#### Phase 4: Evaluation and Submission

- Complete scientific credibility review.
- Complete uniqueness evaluation.
- Run unit and integration tests.
- Finalise documentation.
- Prepare the working demonstration.
- Capture the final Kanban screenshot.
- Prepare the final presentation.


### Final Deliverables

- [ ] Organised GitHub repository.
- [x] README.md with setup and execution instructions.
- [x] PROJECT_REQUIREMENTS.md.
- [x] AGENTS.md.
- [x] requirements.txt.
- [x] Documented VS Code AI coding-agent configuration.
- [x] Primary Knowledge Base.
- [x] Secondary Knowledge Base.
- [x] Three reusable prompt templates.
- [x] Functional Python application.
- [x] Unit and integration tests.
- [x] Meaningful GitHub commits.
- [x] Generic versus customised content comparison.
- [ ] Working application demonstration.
- [ ] Final presentation.
- [ ] Initial, midpoint and final Kanban screenshots.


## 6. AI Coding-Agent Rules

### AI Coding Agents

- ChatGPT for project planning, prompt engineering
  and coding assistance.
- Codex in VS Code is planned for implementation
  and development assistance.

Actual tools used must be documented throughout
the development process.


### What the Agent Is Allowed to Do

- Suggest application architecture.
- Propose technical improvements.
- Generate Python code drafts.
- Implement assigned work packages.
- Assist with debugging.
- Create reusable prompt templates.
- Suggest unit and integration tests.
- Explain technical concepts.
- Improve project documentation.
- Suggest failure scenarios and edge cases.
- Explain implementation trade-offs.


### What the Agent Is Not Allowed to Do

- Access or expose API credentials.
- Process confidential patient information.
- Fabricate scientific research or professional credentials.
- Change project scope without team approval.
- Change shared data contracts without approval.
- Automatically publish Instagram content.
- Merge unreviewed code into the main branch.
- Claim that untested functionality is working.
- Introduce unnecessary dependencies without approval.


### Human Review of AI-Generated Code

- Team members review and understand generated code.
- Shared interfaces and data contracts are approved
  before implementation.
- Component inputs and outputs are explained using
  concrete examples.
- Dependencies and security are reviewed.
- Relevant failure scenarios are tested.
- External APIs are mocked in unit tests.
- Actual Europe PMC responses are inspected before
  finalising shared schemas.
- All relevant tests are executed before merging.
- Scientific references are manually verified.
- Final implementation decisions remain with the team.

Before merging, run:

    python -m pytest -v

Detailed AI coding-agent implementation instructions
will be maintained in AGENTS.md.


### Protection of Secrets and Private Data

- Store API credentials in environment variables.
- Exclude .env from version control.
- Never commit actual API credentials to GitHub.
- Never include confidential information in AI prompts.
- Never expose API credentials in application logs.
- Use public or appropriately authorised research sources.


## 7. Prompt Tracking Log

Meaningful AI coding-agent interactions must be documented,
including architecture, implementation, debugging,
testing and refactoring prompts.

Minor autocomplete suggestions do not need to be recorded.

Actual outcomes and human review decisions must be
documented at card completion.

### Coding-Agent Prompt Log

| Date | Member | Tool / Agent | Card ID | Prompt Goal | Prompt Summary | Outcome | Output Used? | Human Review Notes | Related Commit / PR |
|------|--------|--------------|---------|-------------|----------------|---------|--------------|--------------------|---------------------|
| 2026-12-02 | TODO | ChatGPT | PM-01 | MVP Planning | Define initial project scope and MVP requirements. | Planning draft | TODO | Pending | TODO |
| 2026-12-02 | TODO | ChatGPT | FR-01, FR-04 | Knowledge Base Design | Identify primary and secondary knowledge base requirements. | Planning draft | TODO | Pending | TODO |
| 2026-12-02 | TODO | ChatGPT | FR-02 | API Research | Identify suitable scientific research APIs. | Planning draft | TODO | Pending | TODO |
| 2026-12-03 | TODO | ChatGPT | PM-01 | Requirements Customisation | Consolidate both planning documents into PROJECT_REQUIREMENTS.md. | Requirements draft | TODO | Pending | TODO |
| 2026-12-05 | Yasaman | Codex | FR-03, FR-04 | Implement secondary evidence refresh | Add a Europe PMC refresh wrapper and stable-ID Markdown updates that preserve curated metadata and the existing myth configuration. | Refresh path; full suite: 59 passed, 1 skipped. | Yes | Peer review pending; live API request not run. | PR #9 (113aa5f) |
| 2026-12-03 | Momina | Codex | FR-02 | Research Feasibility | Implement a bounded live Europe PMC feasibility check for the three predefined myths without adding schemas, fixtures, mocks, or a reusable API wrapper. | Script implemented; live execution blocked by local network policy | Pending | Pending | PR #4 |
| 2026-12-03 | Momina | Codex | FR-02 | M-001 Evidence Feasibility | Narrow the live query to person/ability/process/effort praise and child-development terminology; return abstracts and citation metadata for manual assessment. | Query refined; user-confirmed local API run returned HTTP 200 and parseable JSON; candidate evidence and limitations documented | Pending | Pending | PR #4 |
| 2026-12-04 | Momina | Codex | FR-02 | Verified Europe PMC Response | Record the successful local Europe PMC response without expanding into the FR-03 wrapper. | API version 6.9; hitCount 1; PMID 9686450; source MED; Mueller CM and Dweck CS; publication year 1998; JSON parsing successful | Yes | Peer review pending under the shared Definition of Done. | TODO |
| 2026-12-04 | Yasaman | Codex | FR-04 | Curated Evidence Store | Add curated research with source metadata, separate predefined myths from research, and verify metadata/configuration separation. | Research records, myth configuration and focused tests | Yes | Pending peer review; live API retrieval remains under FR-03. | TODO |
| 2026-12-04 | Momina | Codex | TECH-03 | Data Contracts | Implement Pydantic v2 schemas, shared typed interfaces, sample fixtures and structural validation tests. | Five contract models, typed protocols, fixtures and 15 passing tests in the initial implementation. | Yes | Pending peer review; content-specific validation remains under FR-10. | [PR #8](https://github.com/zeynep011/ai-content-creator/pull/8) |
| 2026-12-04 | Momina | Codex | TECH-03 | Peer Feedback Follow-up | Make research and assessment age applicability required, add missing contract validation tests, update TECH-03 documentation, and verify the full suite. | Required age fields and validation regression tests implemented; 22 tests passed at this stage. | Yes | Follow-up review pending. | [PR #8](https://github.com/zeynep011/ai-content-creator/pull/8) |
| 2026-12-05 | Yasaman | Codex | TECH-03 | Traceability Validation | Reject whitespace-only source locators and cover omitted required fields. | Locator normalization and regression tests added; full suite passes 30 tests. | Yes | Pending peer verification. | [PR #8](https://github.com/zeynep011/ai-content-creator/pull/8) |
| 2026-12-05 | TODO | Codex | FR-05 | Implement document processor | Load and parse Markdown documents from both knowledge bases; reject missing, empty or unreadable required files. | Grouped Markdown sources with parsed HTML; pytest: 34 passed | Yes | Peer review pending; repository reference caption is still missing under FR-01. | TODO |
| 2026-12-05 | Momina | Codex | FR-06 | Implement LLM integration | Implement the minimal OpenAI Chat Completions wrapper using shared model settings, environment credentials, timeout handling, sanitized API errors and response validation; add mocked unit tests. | Wrapper and focused tests implemented; full test suite: 51 passed, 1 skipped. Live smoke test passed with `load_dotenv('.env')` and returned `FR-06 smoke test.` | Yes | All three approved acceptance criteria verified; ready for peer review. No commit or PR created. | TODO |
| 2026-12-05 | Momina | Codex | FR-06 | Address PR #11 review feedback | Suppress the provider exception cause from formatted tracebacks and add a regression test using a fake secret. | `from None` added to the sanitized API error path; focused tests: 10 passed; full `tests/` suite: 51 passed, 1 skipped. | Yes | Reviewer-requested change only; awaiting peer verification. | PR #11 |
| 2026-12-05 | TODO | Codex | FR-08 | Implement structured brief generation | Generate a schema-validated brief from supplied myth, research and brand context; accept only traceable source IDs and evidence-supported age applicability; stop when research is absent or evidence is insufficient. | Brief builder and dedicated prompt template implemented; full test suite: 83 passed, 1 skipped. | Yes | User approved the measurable acceptance criteria; peer review pending. | TODO |
| 2026-12-05 | TODO | Codex | FR-12 | Integrate CLI and core pipeline | Wire knowledge-base loading, curated evidence, brief generation and Instagram draft generation into one command-line flow; ensure insufficient evidence stops before post generation. | Core pipeline and CLI implemented; mocked end-to-end tests cover saved draft generation, no matching research, and insufficient evidence. Full suite: 103 passed, 1 skipped. Target Monitor and Iterate remain sequenced after FR-07 and FR-11. | Yes | Core path verified; target and peer review pending. | TODO |
| 2026-12-05 | Team | Codex | QA-03 | Run technical QA and fix structured output | Replace prompt-only JSON expectations with schema-constrained OpenAI responses; rerun unit/integration tests and live CLI generation. | Added typed structured generation for `ContentBrief` and `InstagramPostDraft`, with refusal/incomplete-output handling and focused mocked tests. Focused tests: 46 passed; full suite: 108 passed, 1 skipped. Live CLI smoke succeeded and saved `outputs/qa-smoke-M-001.txt` (ignored); `git diff --check` passed. | Yes | Generated draft is for human review. Europe PMC live check and per-contributor verification remain pending; peer review pending. | TODO |
| 2026-12-05 | TODO | Codex | FR-09 | Implement prompt templates | Add caption generation and quality review prompts, refine the existing brief prompt, and preserve compatibility with the FR-08 renderer. | Three prompt templates implemented; loader and FR-08 compatibility tests: 17 passed. | Yes | User approved the narrowed criteria; peer review pending. | TODO |
| 2026-12-05 | Momina | Codex | FR-10 | Implement publish-ready Instagram content | Reuse the validated FR-08 brief, FR-09 caption prompt, shared LLM wrapper and contracts to generate one traceable Instagram draft; enforce required fields, disclaimer, hashtags and the 2,200-character limit; save a readable draft for human review. | Approved criteria implemented; focused FR-10 and FR-09 prompt-rendering tests: 15 passed; full suite: 98 passed, 1 intentionally skipped; git diff check passed. | Yes | Minor FR-10 dependency adjustment: clarified in the shared caption template that publishable-content length counts spaces and line breaks but excludes internal source IDs and reference metadata; live API testing deferred to integrated MVP testing. Peer and human review pending; no automated publishing or feedback loop implemented. | TODO |
| 2026-12-05 | Momina | Codex | FR-10 | Address peer review feedback | Add a direct-call evidence gate to `generate_instagram_post` so briefs with `evidence_sufficient: false` or category `insufficient_evidence` are rejected before provider invocation or draft saving; add regression coverage. | Implemented with the shared `InsufficientEvidenceError`; focused FR-10 tests: 14 passed; full `tests/` suite: 100 passed, 1 skipped; diff check passed. | Yes | Peer and human review pending. | TODO |
| 2026-12-05 | Momina | Codex | QA-02 | Prepare uniqueness evaluation handoff | Compare generic and customised M-001 Instagram outputs using controlled prompts, document scoring, traceability, editorial principles and Hivemind strategies, and prepare the review handoff. | Three controlled comparisons completed; customised outputs scored higher in each case (6/8, 6/8 and 5/8 versus 4/8 generic), but evidence fidelity scored 1/2 and style variation was not demonstrated. | Yes | Human scientific/editorial review and peer decision pending; QA-02 remains in Review / Testing. | TODO |

| 2026-12-06 | TODO | Codex | FR-13 | Implement isolated interactive menu and review preview | Add a numeric menu that delegates to the existing CLI and a local HTML preview with brand styling and reviewer-only research metadata, without modifying the MVP pipeline. | Feature committed as `b35e12e`; focused tests and the full `tests/` suite passed: 113 passed, 1 skipped. Manual M-001 menu run generated the draft and HTML preview successfully. Approved PR #19 was merged into `main`. | Yes | Peer review and human acceptance completed; Trello checklist synchronisation remains external. | PR #19 |

Additional implementation prompts will be recorded
throughout development.

The planning history does not replace actual
coding-agent implementation evidence.


### Application Prompt Tracking

| ID | Template / Purpose | Owner | Version | Last Reviewed | Notes |
|----|--------------------|-------|---------|---------------|-------|
| P-001 | templates/content_brief.md | TODO | 1.1 | 2026-12-05 | FR-08 brief generation; requires exact source IDs and cited-record age applicability, explicit insufficient-evidence handling, and the six editorial principles. |
| P-002 | templates/caption_generation.md | TODO | 1.2 | 2026-12-05 | FR-09 evidence-based, brand-aligned Instagram post; FR-10 consumes the same template and requests structured draft fields plus the approved publishable-content character-count boundary. FR-09 acceptance criteria, tasks and status remain unchanged. |
| P-003 | templates/quality_review.md | TODO | 1.0 | 2026-12-05 | FR-09 advisory review of evidence, source references, age applicability, editorial principles, style variation, post requirements, and safety. |
| P-004 | Documentation and submission alignment | Momina | 1.0 | 2026-12-06 | Updated README and PROJECT_REQUIREMENTS.md to reflect the merged interactive menu, completed five-stage workflow, acceptance status and separate Kanban/presentation/demo submission activities. |

Prompt templates must:

- Include relevant context from both knowledge bases.
- Distinguish source material from instructions.
- Follow approved brand guidelines.
- Apply all six editorial principles.

**FR-10 verification record (2026-12-05):** `src/post_generation.py` renders
P-002 with the validated `ContentBrief` and supplied `ResearchRecord` values,
validates the structured `InstagramPostDraft`, appends the exact required
disclaimer, rejects unsupported or duplicate citation IDs, enforces three to
five hashtags and the 2,200-character publishable-content limit while
excluding internal source IDs and reference metadata, and saves a readable
draft under `outputs/` by default. It also rejects directly supplied briefs
with insufficient evidence before calling the provider or saving a draft.
Focused FR-10 tests passed: 14. Full `tests/` suite passed: 100 passed, 1
intentionally skipped. Git diff check passed. Live API testing is deferred to
integrated MVP testing. Peer and human review remain pending.
- Support the four Hivemind strategies.
- Avoid unsupported scientific claims.
- Preserve scientific source references.
- Be tested and refined throughout development.
- Be version-controlled through GitHub.

AI-generated quality reviews are advisory and do not
replace human verification.


### Change Log

| Date | Card / Requirement | Original Scope | Change | Reason | Approved By |
|------|--------------------|----------------|--------|--------|-------------|
| 2026-12-05 | QA-03, FR-08, FR-10 | Brief and caption generation requested JSON in prompts, then parsed free-form model text. | Added OpenAI Structured Outputs backed by the existing Pydantic contracts for brief and draft generation, with refusal, incomplete-response, and missing-parse handling plus mocked regression coverage. | Fix live pipeline failures where model output did not validate against the required contracts. | User |
| 2026-12-05 | FR-10 | Direct brief evidence validation was only enforced by FR-08 brief generation. | Added an explicit guard in `generate_instagram_post` for `evidence_sufficient: false` and `insufficient_evidence`, before model invocation and draft persistence, with regression tests. | Close the direct-call validation gap identified in peer review. | User |
| 2026-12-05 | FR-09 | Prompt-template acceptance criteria did not define compatibility, context boundaries, or measurable caption and review coverage. | Approved criteria for the three templates using the existing loader, explicit prompt context, editorial and safety coverage, and advisory review against an approved reference when supplied. | Keep the prompt-only work bounded to FR-09 and avoid pipeline or data-contract changes. | User |
| 2026-12-05 | FR-03, FR-04 | Refresh scientific evidence without overwriting predefined myth configuration. | Added Europe PMC retrieval and stable-ID updates in the established Markdown research format; preserved curated notes and existing records, and marked new results for review. | Meet FR-04 refresh criteria while retaining the approved configuration and current evidence. | User |
| 2026-12-05 | FR-08 | Brief acceptance criteria were broad and did not define source-ID validation, age-scope checks or insufficient-evidence behavior. | Approved measurable criteria requiring exact traceability to supplied records, cited-record age applicability, and stopping when matching research is absent or evidence is insufficient. | Make FR-08 behavior and verification criteria concrete before implementation. | User |
| 2026-12-05 | FR-12 | Pipeline integration was described at a high level. | Defined the core CLI success path, evidence-stop behavior before caption generation or saving, unpublished draft handling, and target integration after FR-07 and FR-11. | Make the core and target acceptance outcomes independently reviewable. | User |
| 2026-12-06 | FR-13 | The MVP had a working CLI but no optional guided selection or visual review surface. | Added an isolated numeric menu and local HTML draft preview; the preview includes a separate source, age-applicability and limitations panel for human review. The approved change is merged into `main`; existing MVP code and pipeline behaviour remain unchanged. | Improve usability and evidence review without expanding the core generation path or adding a UI framework. | User |
| 2026-12-06 | FR-07, FR-11, FR-12, PM-02 | README and requirements still described the Monitor and Iterate stages as pending target work. | Updated the repository documentation and logs to record the completed five-stage workflow, evidence-sufficiency decision, feedback-based revision, merged interactive-menu extension and separate submission boundaries. | Keep README, requirements and logs aligned with the approved project state without changing application code. | User |
| 2026-12-03 | PM-01 | Separate planning documents | Consolidated both documents into one requirements baseline. | Avoid duplicate scope and conflicting requirement IDs. | Pending |
| 2026-12-03 | PM-01, FR-02 | Combined planning document proposed ages 2–6, subject to team approval | Confirmed parents and caregivers of children aged 3–12 as the target audience. | User confirmed the target age range for the project requirements. | User |
| 2026-12-03 | FR-10 | Educational articles or Instagram captions | Confirmed one English Instagram post as the single content format; the MVP output is a text draft, with image and carousel generation out of scope. | User confirmed the content format. | User |
| 2026-12-03 | FR-02 | Parenting topics requiring selection | Retained three predefined parenting myths from the combined document. | Simplify research and content evaluation. | Pending |
| 2026-12-03 | FR-03, FR-07, FR-12 | Different API and pipeline priorities | Initial prototype first, followed by Europe PMC and the five-stage pipeline as intended MVP extensions. | Reduce implementation risk while retaining target functionality. | Pending |
| 2026-12-03 | FR-02 | Original broad feasibility wording | Consolidated acceptance criteria into five measurable outcomes covering API parsing, evidence availability, metadata and applicability, documented decision, and Definition of Done evidence. | Keep the one-week MVP scope minimal and independent of TECH-02 and TECH-03. | User |
| 2026-12-04 | FR-02 | User-confirmed live Europe PMC response was recorded only as provisional evidence. | Recorded the verified API version 6.9 response: `hitCount: 1`, PMID 9686450, source MED, authors Mueller CM and Dweck CS, publication year 1998, and successful JSON parsing. | Complete the Europe PMC response portion of the existing FR-02 acceptance criteria without implementing the FR-03 wrapper. | Pending peer review |

### Team Approval Checklist

- [x] Confirm target audience aged 3–12.
- [ ] Confirm the three predefined parenting myths.
- [ ] Select the first myth based on research feasibility.
- [ ] Confirm fictional psychology practice identity.
- [ ] Approve brand guidelines and parenting philosophy.
- [ ] Approve the reference Instagram caption (factual research claims must have traceable sources or be clearly labelled as hypothetical).
- [x] Confirm one English Instagram post as the sole content format.
- [ ] Confirm Instagram post length and output requirements.
- [ ] Confirm Europe PMC feasibility and contingency.
- [ ] Confirm mandatory final MVP stages.
- [ ] Confirm evaluation criteria and scoring threshold.
- [ ] Assign named work-package owners.
- [x] Add the Trello board link to this document.
- [ ] Confirm the team WIP limit.
- [ ] Approve shared data contracts and interfaces.
- [ ] Agree model settings and technical standards.


### Project Status

This document represents the consolidated project requirements and current
implementation baseline.

The core workflow and the target five-stage Document → Monitor → Brief →
Publish → Iterate workflow are documented as complete, including evidence
sufficiency checks, source traceability and feedback-based revision. The
interactive menu and HTML review preview are merged into `main` and remain an
optional usability extension to the core pipeline.

Repository documentation is maintained here and in `README.md`. Kanban
updates, the final presentation and the working demonstration are separate
submission activities. Trello checklist synchronisation remains an external
project-management task.
