"""Load and render reusable prompt templates."""

from __future__ import annotations

import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TEMPLATES_DIRECTORY = PROJECT_ROOT / "templates"
_VARIABLE_PATTERN = re.compile(r"{{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*}}")


class PromptTemplateError(ValueError):
    """Raised when a prompt template cannot be loaded or rendered."""


def render_prompt_template(
    template_name: str,
    *,
    templates_directory: str | Path = DEFAULT_TEMPLATES_DIRECTORY,
    **variables: str,
) -> str:
    """Load a Markdown template and replace all declared placeholders."""
    if not template_name or Path(template_name).name != template_name:
        raise PromptTemplateError("template_name must be a file name.")

    template_path = Path(templates_directory) / template_name
    try:
        template = template_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise PromptTemplateError(
            f"Could not read prompt template {template_path}."
        ) from error

    required_variables = set(_VARIABLE_PATTERN.findall(template))
    supplied_variables = set(variables)
    missing_variables = required_variables - supplied_variables
    unexpected_variables = supplied_variables - required_variables
    if missing_variables or unexpected_variables:
        details = []
        if missing_variables:
            details.append("missing: " + ", ".join(sorted(missing_variables)))
        if unexpected_variables:
            details.append(
                "unexpected: " + ", ".join(sorted(unexpected_variables))
            )
        raise PromptTemplateError(
            "Prompt template variables do not match (" + "; ".join(details) + ")."
        )

    for name, value in variables.items():
        if not isinstance(value, str):
            raise PromptTemplateError(f"Template variable {name} must be text.")

    rendered = _VARIABLE_PATTERN.sub(
        lambda match: variables[match.group(1)], template
    )
    if not rendered.strip():
        raise PromptTemplateError(f"Prompt template {template_path} is empty.")
    return rendered
