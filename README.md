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

The repository contains the initial project scaffold and curated FR-04 research records for myth M-001. FR-02 feasibility evidence confirms that the M-001 records are relevant, traceable and limited to the documented age coverage of approximately 10–11 years within the 3–12 target audience. The records do not support generalisation to ages 3–9 or 12.

The FR-02 Europe PMC smoke test used PMID 9686450 with `EXT_ID:9686450 AND SRC:MED`, `format=json` and `pageSize=1`. The verified local response used API version 6.9, returned `hitCount: 1`, identified PMID `9686450` from source `MED`, listed authors Mueller CM and Dweck CS, and reported publication year 1998. JSON parsing succeeded. This is an FR-02 feasibility smoke test only; the production Europe PMC wrapper remains a Target feature under FR-03. An end-to-end content generation command is not available yet. See [PROJECT_REQUIREMENTS.md](PROJECT_REQUIREMENTS.md) for the planned functionality and acceptance criteria.

### FR-02 feasibility assessment

- **Myth assessed:** M-001, “Praising children for being smart makes them more motivated to learn.”
- **Evidence assessment:** The curated records are relevant to intelligence/person praise and motivation, and preserve source metadata, findings, limitations and evidence type. The records support cautious discussion of older primary-school children, not a general claim for every child aged 3–12.
- **Age applicability:** The directly documented comparison is approximately ages 10–11. The evidence notes explicitly prohibit generalising to ages 3–9 or 12 without additional evidence.
- **Feasibility decision:** M-001 is feasible for a bounded, evidence-aware prototype discussion using the curated records; it is not feasible to claim coverage of the full 3–12 audience from these records alone.
- **Evidence gaps:** The live Europe PMC response is verified, but source-by-source scientific review and evidence coverage across preschool and older children remain limited. The repository still has no production research API wrapper, missing-field handling, timeout handling or refresh workflow; those remain FR-03/FR-07 scope.
