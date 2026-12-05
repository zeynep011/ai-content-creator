import pytest

from src.prompt_templates import render_prompt_template


TEMPLATE_CASES = [
    (
        "content_brief.md",
        {
            "myth_id": "M-001",
            "myth_statement": "Sample myth",
            "target_audience": "Parents and caregivers",
            "brand_context": "Sample brand context",
            "research_records": "[]",
        },
    ),
    (
        "caption_generation.md",
        {
            "user_request": "Write an educational post.",
            "myth_id": "M-001",
            "myth_statement": "Sample myth",
            "content_brief": "Sample validated brief",
            "brand_context": "Sample primary knowledge",
            "research_records": "[]",
            "editorial_reference_status": "illustrative",
            "editorial_reference": "Sample style reference",
        },
    ),
    (
        "quality_review.md",
        {
            "user_request": "Review the draft.",
            "content_draft": "Sample caption",
            "myth_id": "M-001",
            "myth_statement": "Sample myth",
            "content_brief": "Sample validated brief",
            "brand_context": "Sample primary knowledge",
            "research_records": "[]",
            "editorial_reference_status": "not supplied",
            "editorial_reference": "No reference supplied",
        },
    ),
]


@pytest.mark.parametrize(
    ("template_name", "variables"),
    TEMPLATE_CASES,
    ids=[case[0] for case in TEMPLATE_CASES],
)
def test_prompt_templates_render_with_required_context(
    template_name: str,
    variables: dict[str, str],
) -> None:
    rendered = render_prompt_template(template_name, **variables)

    assert rendered.strip()
    assert "{{" not in rendered
