
## Technical Standards and Coding Conventions

### 1. Python Coding Standards

- Follow PEP 8 coding conventions.
- Use snake_case for functions, variables, and file names.
- Use PascalCase for class names.
- Use UPPER_CASE for constants.
- Use descriptive variable and function names.
- Add docstrings to reusable functions and classes.
- Use type hints where appropriate.
- Keep functions small and focused on one responsibility.
- Avoid duplicated code.

### 2. Project Structure and Responsibilities

- config/: Application configuration and model settings.
- knowledge_base/: Primary and secondary knowledge sources.
- src/: Core application logic and reusable modules.
- templates/: Reusable prompt templates.
- tests/: Automated tests.

Keep configuration, business logic, prompts, and API
integration separate.

### 3. Helper Functions

- Place reusable helper functions inside src/.
- Avoid duplicating helper functions across modules.
- Each helper function should have one clear responsibility.
- Use descriptive input parameters and return values.
- Validate inputs before processing.

### 4. API Wrapper Standards

- Keep external API calls in dedicated modules.
- Separate LLM API calls from scientific research API calls.
- Use environment variables for API keys.
- Never hardcode API keys.
- Set request timeouts.
- Handle API failures and invalid responses.
- Return consistent and predictable data structures.
- Do not expose API keys in logs or error messages.

### 5. LLM Message Roles

- System or developer message: Defines the AI role, behavior,
  content standards, and restrictions.
- User message: Provides the task, selected parenting myth,
  and relevant knowledge base context.
- Assistant message: Contains the generated response.

Keep reusable prompts in the templates/ folder.

### 6. Model Configuration

- Store default model settings in `config/model_settings.json`.
- Use `gpt-4o-mini` as the MVP default model; `OPENAI_MODEL` in `.env` may override it.
- Use temperature `0.3` where the selected API endpoint supports temperature.
- Use an application output token limit of `1500`; map it to the parameter required by the selected API endpoint.
- Avoid hardcoding model settings across multiple modules.
- Use consistent model settings when comparing outputs.

### 7. Knowledge Base Standards

- Store primary and secondary knowledge in Markdown files.
- Keep brand guidelines separate from scientific research.
- Include source references for scientific claims.
- Do not fabricate research findings or citations.
- Do not use vector databases, embeddings, or RAG.
- Load relevant Markdown content directly into prompts.

### 8. Error Handling

- Use try-except blocks for external API requests.
- Handle missing files and invalid inputs.
- Provide clear and meaningful error messages.
- Avoid silently ignoring exceptions.
- Use logging where appropriate.

### 9. Testing Standards

- Use pytest as the testing framework.
- Store tests inside the tests/ directory.
- Name test files test_*.py.
- Name test functions test_*.
- Test normal inputs, invalid inputs, and failure cases.
- Mock external API calls during unit tests.
- Do not require real API keys for unit tests.
- Run all tests before submitting a pull request.

### 10. Dependency Management

- Maintain dependencies in requirements.txt.
- Pin tested dependency versions where required.
- Document newly added dependencies.
- Avoid unnecessary packages.

### 11. Security Standards

- Store sensitive credentials in a local .env file.
- Include .env in .gitignore.
- Use .env.example with placeholder values.
- Never commit actual API keys or credentials.
- Do not process real patient or child-identifiable data.

### 12. Git and Collaboration

- Create a feature branch for each task.
- Use descriptive commit messages.
- Pull the latest changes before starting new work.
- Submit changes through a pull request.
- Follow the existing shared Definition of Done.
- Obtain peer review before marking a task as Done.

### 13. Acceptance Criteria Workflow

This workflow applies to future work and outstanding work already in progress.
Previously approved work should not be reopened solely because of these
procedural differences.

- Read `PROJECT_REQUIREMENTS.md` before starting a card.
- Identify dependencies and propose concise, measurable and testable acceptance criteria.
- Obtain human approval before implementation.
- Record approved criteria in `PROJECT_REQUIREMENTS.md` as the single source of truth.
- Synchronise the corresponding Trello Acceptance Criteria checklist when Trello access is available.
- Replace outdated criteria, avoid duplicates and preserve unrelated checklists.
- If Trello access is unavailable, report the criteria for manual synchronisation.
- Never mark acceptance criteria as complete without verification.

# Shared Definition of Done

Both team members use this root-level `AGENTS.md` as the shared Definition of Done.

A task is done when:

- All tasks and acceptance criteria are met.
- Relevant tests pass.
- GitHub, documentation, and prompt tracking are updated where applicable.
- Another team member verifies the acceptance criteria and approves the work.

After completing a task, provide the reviewer with a short implementation summary and test results.

## Review Workflow

- The card owner moves the card to **Review / Testing** after completing the work and its acceptance criteria.
- The reviewing team member verifies the acceptance criteria and is the only person who moves the card to **Done**.
- Codex must never approve its own work.

This shared file is the only Definition of Done and review workflow document needed for the MVP.
No additional review documents, checklists, or automation are required.
