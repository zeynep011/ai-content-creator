# Parenting Psychology Myth Buster

Python project scaffold for generating brand-aligned content from project knowledge bases and prompt templates.

## Requirements

- Git
- Python 3.11 or newer
- Visual Studio Code (recommended)

## Clone and open the project

Clone the shared repository, then open the repository root folder in VS Code. The root folder is the one containing `README.md`, `requirements.txt`, and `src/`.

```powershell
git clone <repository-url> ai-content-creator
cd ai-content-creator
code .
```

Replace `<repository-url>` with the team's GitHub repository URL. If the repository is already cloned, open that same root folder and run `git pull` to get the latest committed structure.

## Create a local Python environment

Each team member creates their own virtual environment. It stays out of Git and does not need to be copied between computers.

### Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

In VS Code, select the interpreter in the project `.venv`: `.venv/Scripts/python.exe` on Windows or `.venv/bin/python` on macOS/Linux. Recommended extensions are listed in `.vscode/extensions.json`.

## Configure local credentials

Copy `.env.example` to `.env` and add your own API key to `.env`. Keep `.env` local; it is excluded from Git. Do not put credentials in `.env.example`, source files, prompts, or commits. The application scaffold does not yet make a live API call, so an API key is only needed when using the implemented LLM integration.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

macOS or Linux:

```bash
cp .env.example .env
```

## Repository structure

```text
ai-content-creator/
|-- .env.example
|-- .gitignore
|-- .vscode/
|   `-- extensions.json
|-- PROJECT_REQUIREMENTS.md
|-- README.md
|-- requirements.txt
|-- config/
|   |-- model_settings.json
|   `-- predefined_myths.json
|-- knowledge_base/
|   |-- primary/
|   |   |-- brand_guidelines.md
|   |   |-- product_specs.md
|   |   `-- past_content/
|   |       `-- .gitkeep
|   `-- secondary/
|       |-- competitor_analysis.md
|       |-- market_trends.md
|       `-- research.md
|-- src/
|   |-- content_pipeline.py
|   |-- document_processor.py
|   |-- knowledge_base.py
|   |-- llm_integration.py
|   |-- main.py
|   `-- prompt_templates.py
|-- tests/
|   |-- pytest.ini
|   |-- test_setup.py
|   `-- test_secondary_knowledge_base.py
`-- templates/
    `-- content_prompt.md
```

Keep required empty folders represented by a tracked `.gitkeep` file so they appear after cloning. Add project files under these shared folders and commit/push them for colleagues to receive the same structure. Local `.venv`, `.env`, and generated `outputs/` are intentionally not shared.

## Current status

The repository contains the initial project scaffold and curated FR-04 research records for myth M-001. Europe PMC live retrieval remains a Target feature under FR-03; an end-to-end content generation command is not available yet. See [PROJECT_REQUIREMENTS.md](PROJECT_REQUIREMENTS.md) for the planned functionality and acceptance criteria.
