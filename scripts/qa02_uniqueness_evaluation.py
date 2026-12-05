"""Run the controlled QA-02 generic-versus-customised evaluation.

The evaluator is intentionally separate from production code. It preserves
the existing one-myth baseline and creates three controlled M-001 comparison
pairs for human review. Live generation occurs only when a team member runs
this script locally with configured credentials.
"""

from __future__ import annotations

import argparse
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from src import content_pipeline, post_generation
from src.document_processor import PROJECT_ROOT, load_knowledge_bases
from src.knowledge_base import load_research_records
from src.llm_integration import generate_text, load_model_settings
from src.main import DEFAULT_MYTH_CONFIGURATION, DEFAULT_RESEARCH_DOCUMENT
from src.main import _load_predefined_myth
from src.pipeline import load_approved_research_records, run_content_pipeline


DEFAULT_OUTPUT_ROOT = PROJECT_ROOT / "docs" / "qa02" / "runs"
MYTH_ID = "M-001"
TARGET_AUDIENCE = "Parents and caregivers of children aged 3-12"
APPLICABLE_AGE_GROUP = (
    "Fifth-grade students in the reported comparison; approximately ages 10-11."
)
CONTENT_ANGLES = {
    "A": "Two children receiving different types of praise.",
    "B": "A child praised for being smart who subsequently faces a harder task.",
    "C": "A parent responding to a child's mistake.",
}

GENERIC_SYSTEM_MESSAGE = (
    "You are a general-purpose assistant writing one English Instagram post "
    "for parents. Use only the request below. Do not use a company brand, "
    "custom knowledge base, supplied research records, or fictional practice "
    "identity. Do not invent citations or claim unsupported scientific facts."
)

SCORING_RUBRIC = """## Provisional scoring rubric

Score each output from 0 to 2 using the same observable definitions:

| Criterion | 0 = Not met | 1 = Partially met | 2 = Met |
|---|---|---|---|
| Specificity | Generic advice with no meaningful topic detail. | Includes some topic detail but remains broad or interchangeable. | Gives concrete, topic-specific information that would not be interchangeable with generic parenting advice. |
| Storytelling | No relatable or scientifically consistent scenario. | A scenario is present but predictable, thin or weakly connected to the evidence. | A relatable scenario makes the evidence understandable without presenting fiction as research. |
| Brand voice | No identifiable practice perspective or conflicts with the brand. | Some brand terminology or tone appears, but the perspective is mostly generic. | The practice philosophy, terminology and professional tone meaningfully shape the content. |
| Evidence fidelity and nuance | Unsupported, fabricated or materially overgeneralised claims. | Mostly grounded but missing important uncertainty, limitations or age boundaries. | Claims and source IDs are traceable, and limitations, uncertainty, age applicability and correlation/causation are handled accurately. |

The customised total exceeding the generic total, evidence fidelity scoring 2,
and absence of scientific or safety violations remain the QA-02 acceptance
conditions. These provisional scores require human and peer review.
"""


def parse_arguments() -> argparse.Namespace:
    """Parse command-line options for a local QA-02 run."""
    parser = argparse.ArgumentParser(
        description="Generate and document three QA-02 M-001 comparisons."
    )
    parser.add_argument(
        "--output-root",
        type=Path,
        default=DEFAULT_OUTPUT_ROOT,
        help="Git-tracked directory where the timestamped run is created.",
    )
    return parser.parse_args()


def _generic_user_message(angle: str) -> str:
    """Build a generic-baseline request for one controlled content angle."""
    return f"""Write one generic ChatGPT-style Instagram post for this comparison.

Parenting myth: Praising children for being smart makes them more motivated to learn.
Target audience: {TARGET_AUDIENCE}
Applicable age group: {APPLICABLE_AGE_GROUP}
Content angle: {angle}
Format: English Instagram post with a headline, relatable scenario, explanation,
practical takeaway, limitations, the exact disclaimer below, and three to five
hashtags.

The post is a neutral baseline. Do not mention Growing Minds Psychology or any
custom practice philosophy. Do not cite supplied research records. Keep the
publishable content within 2,200 characters.

Required disclaimer: "This content is educational and does not constitute clinical advice."
"""


def _recording_structured_generator(
    original_generator: Any,
    prompt_records: list[dict[str, str]],
    comparison_label: str,
):
    """Wrap structured generation so customised prompts are saved by comparison."""

    def generate_and_record(
        system_message: str,
        user_message: str,
        response_model: type,
        **kwargs: Any,
    ) -> Any:
        prompt_records.append(
            {
                "comparison": comparison_label,
                "label": response_model.__name__,
                "system_message": system_message,
                "user_message": user_message,
            }
        )
        return original_generator(
            system_message,
            user_message,
            response_model,
            **kwargs,
        )

    return generate_and_record


def _write_text(path: Path, content: str) -> None:
    """Write a UTF-8 text artifact and fail clearly if it cannot be saved."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def _write_custom_prompts(
    evaluation_dir: Path,
    prompt_records: list[dict[str, str]],
) -> None:
    """Save each customised pipeline prompt with comparison labels and roles."""
    for record in prompt_records:
        filename = (
            f"customised_brief_prompt_{record['comparison']}.txt"
            if record["label"] == "ContentBrief"
            else f"customised_caption_prompt_{record['comparison']}.txt"
        )
        _write_text(
            evaluation_dir / filename,
            "SYSTEM MESSAGE\n\n"
            + record["system_message"]
            + "\n\nUSER MESSAGE\n\n"
            + record["user_message"],
        )


def _write_review_templates(evaluation_dir: Path, model_name: str) -> None:
    """Save scoring, claim-audit, Hivemind and presentation review artifacts."""
    comparisons = "\n".join(
        f"| {label} | {angle} |  |  |  |  |  |"
        for label, angle in CONTENT_ANGLES.items()
    )
    _write_text(
        evaluation_dir / "qa02_scoring_template.md",
        f"""# QA-02 Uniqueness Evaluation

Status: Awaiting human scoring and peer review
Generated at (UTC): {datetime.now(timezone.utc).isoformat()}
Myth: M-001 — Praising children for being smart makes them more motivated to learn.
Target audience: {TARGET_AUDIENCE}
Applicable age group: {APPLICABLE_AGE_GROUP}
Model used for both outputs: {model_name}

## Controlled comparison

The three comparisons use the same myth, audience, applicable age group, model,
Instagram format and approximate length. Each generic prompt excludes the custom
knowledge bases and practice identity. Each customised prompt uses the approved
knowledge bases and existing project templates.

## Scoring rubric

{SCORING_RUBRIC}

## Consolidated scoring

| Comparison | Angle | Generic total | Customised total | Evidence fidelity | Reviewer notes |
|---|---|---:|---:|---:|---|
{comparisons}

## Required QA checks

| Check | Evidence / reviewer notes |
|---|---|
| Myth-busting without assuming the verdict |  |
| Storytelling |  |
| Scientific credibility |  |
| Distinctive perspective |  |
| Natural voice |  |
| Avoiding AI slop |  |
| Human in the loop |  |
| Style variation |  |
| Contextual placement |  |
| Iterative prompt engineering |  |

## Acceptance decision

- Customised output exceeds generic output in each comparison: [ ] Yes [ ] No
- Customised evidence fidelity receives 2 where applicable: [ ] Yes [ ] No
- No scientific or safety violations: [ ] Yes [ ] No
- Scientific references and age applicability are traceable: [ ] Yes [ ] No
- Human reviewer: ____________________
- Peer reviewer: ____________________
- Final decision: [ ] Meets QA-02 [ ] Does not meet QA-02

## Reviewer notes

Document concrete differences in brand perspective, specificity, storytelling,
scientific nuance, practical usefulness and avoidance of AI slop. AI assistance
may support the assessment, but the final decision must be made by a human team
member.
""",
    )
    _write_text(
        evaluation_dir / "claim_source_verification.md",
        """# QA-02 Claim-to-Source Verification

Complete this record during human scientific review. Add one row for every
scientific claim in each customised output and verify it against the supplied
research records only.

| Comparison | Claim or wording | Source ID(s) | Supported finding | Limitation / age boundary | Correlation vs causation check | Result | Reviewer note |
|---|---|---|---|---|---|---|---|
| A |  |  |  |  |  |  |  |
| B |  |  |  |  |  |  |  |
| C |  |  |  |  |  |  |  |

Result values: PASS, REVISE, or NOT ASSESSED. This record does not replace
human scientific review or publication approval.
""",
    )
    _write_text(
        evaluation_dir / "hivemind_evidence.md",
        """# QA-02 Hivemind Evidence

Complete the status and reviewer notes after inspecting the saved artifacts.

| Strategy | Evidence in this evaluation | Artifact(s) | Status | Reviewer notes |
|---|---|---|---|---|
| Human in the loop | Human scoring, editorial feedback, scientific review and approval | `qa02_scoring_template.md`, `claim_source_verification.md` | Pending human review |  |
| Style variation | Three M-001 scenarios and different narrative structures | `customised_output_A.txt`, `customised_output_B.txt`, `customised_output_C.txt` | Pending human review |  |
| Contextual placement — unique point of view | Brand philosophy, practice terminology, supplied research and age limits shape the customised prompts and outputs | `customised_*_prompt_*.txt`, customised outputs | Pending human review |  |
| Iterative prompt engineering | Preserved baseline, recorded weaknesses, refined template and subsequent comparisons | `iteration_notes.md`, baseline artifacts and comparison artifacts | Pending human review |  |

Human reviewer: ____________________
Peer reviewer: ____________________
""",
    )
    _write_text(
        evaluation_dir / "iteration_notes.md",
        """# QA-02 Iteration Notes

## Preserved initial baseline

The earlier M-001 comparison is preserved under `outputs/qa02/` and is not
overwritten. Its identified weaknesses were limited differentiation from
generic AI, a weakly expressed therapeutic perspective, limited actionable
parent guidance and scientific wording that could overgeneralise the supplied
evidence.

## Refinement applied

The reusable caption-generation template now asks for concrete parent-facing
examples, explicit correlation-versus-causation language, cautious age wording,
and practice philosophy expressed through the recommendation. The evaluation
also requests three controlled M-001 angles to assess narrative variation.

## Result

Complete the comparison findings after inspecting the generated artifacts.
Preserve unsuccessful outputs and do not mark QA-02 complete before human and
peer review.
""",
    )

    excerpt_sections: list[str] = []
    for label, angle in CONTENT_ANGLES.items():
        generic_path = evaluation_dir / f"generic_output_{label}.txt"
        custom_path = evaluation_dir / f"customised_output_{label}.txt"
        if generic_path.exists() and custom_path.exists():
            generic = generic_path.read_text(encoding="utf-8").strip()
            custom = custom_path.read_text(encoding="utf-8").strip()
            excerpt_sections.append(
                f"## Comparison {label} — {angle}\n\n"
                f"**Generic excerpt:** {generic[:500]}\n\n"
                f"**Customised excerpt:** {custom[:500]}\n"
            )
    _write_text(
        evaluation_dir / "presentation_summary.md",
        f"""# QA-02 Presentation Summary

## Slide 1 — Beyond Generic AI Content

Method: three controlled comparisons using the same M-001 myth, target
audience, model (`{model_name}`), Instagram format and approximate length.
Only the customised generation receives the primary and secondary knowledge
bases. Results and scores below require human verification.

{SCORING_RUBRIC}

### Comparison excerpts

{chr(10).join(excerpt_sections)}

### Consolidated results

| Comparison | Generic total | Customised total | Evidence fidelity | Scientific/safety review | Status |
|---|---:|---:|---:|---|---|
| A | Pending | Pending | Pending | Pending | Human review |
| B | Pending | Pending | Pending | Pending | Human review |
| C | Pending | Pending | Pending | Pending | Human review |

## Slide 2 — How We Avoid AI Slop

See `hivemind_evidence.md` for the evidence record. The evaluation is designed
to demonstrate human review, varied storytelling, contextual placement of the
practice viewpoint and iterative prompt refinement. These claims remain
pending human verification.

## Limitations

This is an MVP evaluation of one parenting myth relative to a selected generic
baseline. It does not claim universal superiority over ChatGPT or establish
that the system will differentiate equally for every future topic.
""",
    )


def run_evaluation(output_root: Path) -> Path:
    """Generate three controlled QA-02 comparisons and review artifacts."""
    load_dotenv(PROJECT_ROOT / ".env")
    settings = load_model_settings()
    model_name = os.getenv("OPENAI_MODEL", settings.model)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    evaluation_dir = output_root / f"m001_{timestamp}"
    evaluation_dir.mkdir(parents=True, exist_ok=False)

    knowledge_bases = load_knowledge_bases()
    myth = _load_predefined_myth(MYTH_ID, DEFAULT_MYTH_CONFIGURATION)
    raw_research = load_research_records(DEFAULT_RESEARCH_DOCUMENT)
    research_records = load_approved_research_records(raw_research)
    primary = knowledge_bases["primary"]
    brand_context = "\n\n".join(
        primary[path].content
        for path in ("brand_guidelines.md", "product_specs.md")
    )
    reference_paths = sorted(
        path for path in primary if path.startswith("past_content/")
    )
    editorial_reference = primary[reference_paths[0]].content

    prompt_records: list[dict[str, str]] = []
    original_brief_generator = content_pipeline.generate_structured
    original_post_generator = post_generation.generate_structured
    try:
        for label, angle in CONTENT_ANGLES.items():
            generic_prompt = _generic_user_message(angle)
            _write_text(
                evaluation_dir / f"generic_prompt_{label}.txt",
                "SYSTEM MESSAGE\n\n"
                + GENERIC_SYSTEM_MESSAGE
                + "\n\nUSER MESSAGE\n\n"
                + generic_prompt,
            )
            generic_output = generate_text(GENERIC_SYSTEM_MESSAGE, generic_prompt)
            _write_text(evaluation_dir / f"generic_output_{label}.txt", generic_output)

            recording_generator = _recording_structured_generator(
                original_brief_generator,
                prompt_records,
                label,
            )
            content_pipeline.generate_structured = recording_generator
            post_generation.generate_structured = recording_generator
            run_content_pipeline(
                myth,
                research_records,
                brand_context,
                user_request=(
                    "Create the customised evidence-grounded Instagram draft "
                    f"for QA-02 comparison {label}. Use this content angle: {angle} "
                    "and vary the narrative structure while preserving scientific caution."
                ),
                editorial_reference_status=(
                    "Hypothetical style-only reference; it is not scientific evidence."
                ),
                editorial_reference=editorial_reference,
                output_path=evaluation_dir / f"customised_output_{label}.txt",
            )
    finally:
        content_pipeline.generate_structured = original_brief_generator
        post_generation.generate_structured = original_post_generator

    _write_custom_prompts(evaluation_dir, prompt_records)
    _write_review_templates(evaluation_dir, model_name)
    return evaluation_dir


def main() -> int:
    """Run the evaluation and print the artifact directory."""
    args = parse_arguments()
    evaluation_dir = run_evaluation(args.output_root)
    print(f"QA-02 artifacts saved to: {evaluation_dir}")
    print("Complete qa02_scoring_template.md and claim_source_verification.md during human review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
