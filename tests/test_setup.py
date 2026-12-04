from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_project_folders():
    """Check that the required project folders exist."""
    required_folders = [
        "config",
        "knowledge_base",
        "src",
        "templates",
        "tests",
    ]

    for folder in required_folders:
        path = PROJECT_ROOT / folder
        assert path.is_dir(), f"Missing required project folder: {folder}"


def test_agents_file():
    """Check that the shared agent instructions file exists."""
    path = PROJECT_ROOT / "AGENTS.md"
    assert path.is_file(), "Missing shared agent instructions file: AGENTS.md"


def test_requirements_file():
    """Check that the dependency file exists."""
    path = PROJECT_ROOT / "requirements.txt"
    assert path.is_file(), "Missing dependency file: requirements.txt"


def test_gitignore_file():
    """Check that the gitignore file exists."""
    path = PROJECT_ROOT / ".gitignore"
    assert path.is_file(), "Missing Git ignore file: .gitignore"
