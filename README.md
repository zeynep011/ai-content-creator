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

Copy `.env.example` to `.env` and add your own API key to `.env`. Keep `.env` local; it is excluded from Git. Do not put credentials in `.env.example`, source files, prompts, or commits. Generating a draft through the CLI makes OpenAI API calls and requires a valid key. Unit and integration tests use mocked API clients and do not require live credentials.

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
|   |-- pipeline.py
|   |-- prompt_templates.py
|   `-- research_api.py
|-- tests/
|   |-- pytest.ini
|   |-- test_setup.py
|   |-- test_knowledge_base.py
|   |-- test_research_api.py
|   `-- test_secondary_knowledge_base.py
`-- templates/
    `-- content_prompt.md
```

Keep required empty folders represented by a tracked `.gitkeep` file so they appear after cloning. Add project files under these shared folders and commit/push them for colleagues to receive the same structure. Local `.venv`, `.env`, and generated `outputs/` are intentionally not shared.

## Secondary research and refresh

`config/predefined_myths.json` stores the predefined myth IDs and Europe PMC search keywords separately from `knowledge_base/secondary/research.md`. The research document keeps citation metadata, abstracts or excerpts, findings, limitations, evidence type, relevant ages and retrieval dates in Markdown records keyed by stable source IDs.

Refresh one myth's research from the repository root:

```python
from pathlib import Path

from src.research_api import refresh_research_from_europe_pmc

records = refresh_research_from_europe_pmc(
    "M-001",
    Path("config/predefined_myths.json"),
    Path("knowledge_base/secondary/research.md"),
)
```

The refresh reads the existing myth configuration and only writes the research document. It updates source metadata by stable ID, retains existing curated findings and limitations, and marks new results for human review before they are used in content.

## Current status

The repository contains the initial project scaffold and curated FR-04 research records for myth M-001. FR-02 feasibility evidence confirms that the M-001 records are relevant, traceable and limited to the documented age coverage of approximately 10–11 years within the 3–12 target audience. The records do not support generalisation to ages 3–9 or 12.

The repository includes an on-demand Europe PMC refresh wrapper, the core brief-to-draft CLI, and the documented five-stage workflow: Document, Monitor, Brief, Publish and Iterate. The Monitor stage retrieves or refreshes evidence on demand, preserves source metadata and applies an evidence-sufficiency decision before generation. The Iterate stage applies human feedback and rechecks evidence, limitations and brand alignment before a revised draft is accepted. New API records require human review before use.

The FR-02 Europe PMC smoke test used PMID 9686450 with `EXT_ID:9686450 AND SRC:MED`, `format=json` and `pageSize=1`. The verified local response used API version 6.9, returned `hitCount: 1`, identified PMID `9686450` from source `MED`, listed authors Mueller CM and Dweck CS, and reported publication year 1998. JSON parsing succeeded. This records FR-02 feasibility evidence; the on-demand production refresh wrapper is implemented under FR-03. See [PROJECT_REQUIREMENTS.md](PROJECT_REQUIREMENTS.md) for the functional requirements and acceptance criteria.

### Generate a core pipeline draft

Set `OPENAI_API_KEY` in `.env` (or in the process environment), then run from the repository root:

```powershell
python -m src.main --myth-id M-001
```

The command loads the primary and secondary knowledge bases, uses only curated research records, generates a validated content brief and Instagram draft, and saves the draft under `outputs/`. Choose an explicit destination with `--output path/to/draft.txt`, or give additional direction with `--user-request "..."`. If no matching evidence is available or the brief assessment finds the evidence insufficient, the command stops without generating or saving a caption. Drafts are for human review and are not published automatically.

### Optional interactive menu and review preview

The isolated MVP extension provides a numeric terminal menu while preserving
the existing CLI pipeline:

```powershell
python -m src.interactive_menu
```

The menu delegates generation to the existing `src.main` path. After a
successful draft is saved, it creates a local HTML preview beside the text
draft:

```text
outputs/instagram_draft_M-001_preview.html
```

The preview uses the approved brand colours and shows the Instagram-style
draft separately from an internal research-review panel. The review panel
contains matched source metadata, age applicability and curated limitations;
it is not part of the Instagram post and does not approve or publish content.
This optional usability extension is merged into `main`; the core MVP command
and pipeline remain unchanged.

## Run tests and API smoke checks

From the repository root, run the unit and mocked integration suite with:

```powershell
python -m pytest tests -v
```

The optional live Europe PMC smoke test checks that the public API returns a parseable response for the known PMID. It requires outbound network access.

```powershell
$env:RUN_LIVE_EUROPE_PMC_TESTS = "1"
python -m pytest -v tests/test_fr02_research_feasibility.py -k europe_pmc
```

To smoke-test the live OpenAI integration, configure `OPENAI_API_KEY` as described above and run the core pipeline command. It sends brief and caption requests and saves a draft for review.

### FR-02 feasibility assessment

- **Myth assessed:** M-001, “Praising children for being smart makes them more motivated to learn.”
- **Evidence assessment:** The curated records are relevant to intelligence/person praise and motivation, and preserve source metadata, findings, limitations and evidence type. The records support cautious discussion of older primary-school children, not a general claim for every child aged 3–12.
- **Age applicability:** The directly documented comparison is approximately ages 10–11. The evidence notes explicitly prohibit generalising to ages 3–9 or 12 without additional evidence.
- **Feasibility decision:** M-001 is feasible for a bounded, evidence-aware prototype discussion using the curated records; it is not feasible to claim coverage of the full 3–12 audience from these records alone.
- **Evidence gaps:** The live Europe PMC response is verified, but source-by-source scientific review and evidence coverage across preschool and older children remain limited. The refresh wrapper handles missing metadata and request failures; source-by-source review and extending monitoring into the content pipeline remain future work.
