# Roadmap and progress

This is the project source of truth for milestone status. Update it whenever implementation work changes the current state or next steps.

## Current state

**Overall status:** M1 implementation in progress  
**Completed:** M0 documentation baseline and M1 CLI bootstrap  
**Current focus:** Build the application-context workflow on top of the working CLI foundation.

## M0: Project foundation and documentation

**Status:** Complete

- [x] Confirm product direction and initial scope.
- [x] Confirm Python 3.13 and CLI-first interface.
- [x] Confirm SQLite plus JSON artifacts.
- [x] Confirm interactive workflow with approval gates.
- [x] Confirm OpenAI and Ollama as initial LLM providers.
- [x] Establish overview, requirements, architecture, data-model, security, and development documents.
- [x] Create Mermaid architecture diagrams.
- [x] Establish the developer setup and documentation update process.
- [x] Commit the documentation baseline.

**Exit criteria:** Project direction, initial scope, architecture, diagrams, data contracts, security boundaries, and setup instructions are documented.

## M1: First working vertical slice

**Status:** In progress

### M1.1: CLI and project foundation

- [x] Initialize Python 3.13 package metadata in pyproject.toml.
- [x] Add the Typer CLI entry point.
- [x] Implement orpheus --help and orpheus --version.
- [x] Implement orpheus init <project>.
- [x] Create project directories and project.json manifests.
- [x] Store project metadata in SQLite.
- [x] Prevent duplicate project initialization and accidental directory overwrite.
- [x] Add baseline automated tests for CLI and project initialization.
- [x] Add .gitignore for secrets, virtual environments, and runtime project data.
- [x] Document local setup and CLI usage.

**M1.1 verification:** CLI help, version, project initialization, SQLite record creation, manifest creation, and duplicate rejection were exercised. Seven automated tests passed in the development environment.

### M1.2: Application context workflow

- [ ] Add central configuration loading.
- [ ] Define Pydantic schemas for application context and clarification questions.
- [ ] Define a small LLM provider protocol.
- [ ] Implement the OpenAI provider.
- [ ] Implement the Ollama provider.
- [ ] Add provider selection through configuration and environment variables.
- [ ] Add interactive application description input.
- [ ] Implement a clarification loop that asks only material questions.
- [ ] Generate and validate application_context.json.
- [ ] Add context display and user review.
- [ ] Add explicit context approval and version/hash tracking.

### M1.3: Vulnerability planning workflow

- [ ] Define Pydantic schemas for vulnerability scope.
- [ ] Generate vulnerability classes from approved application context.
- [ ] Require a rationale and related application features for each proposed class.
- [ ] Record assumptions, unknowns, priority, and confidence.
- [ ] Add scope display, review, and revision.
- [ ] Add explicit scope approval and version/hash tracking.
- [ ] Add unit and workflow tests for approval enforcement.
- [ ] Demonstrate the complete vertical slice without HexBrain calls.

**M1 exit criteria:** A user can create a project, describe an application, answer clarifying questions, review and approve a valid application-context artifact, then review and approve a justified vulnerability scope. No HexBrain calls are required to complete M1.

## M2: HexBrain research integration

**Status:** Not started

- [ ] Re-check current HexBrain API documentation and terms before implementation.
- [ ] Define an intelligence-provider protocol.
- [ ] Implement HexBrain REST client and credential handling.
- [ ] Add shared rate-limit budgeting, timeouts, retries, and caching.
- [ ] Map approved vulnerability classes to focused queries.
- [ ] Normalize relevant reports, playbooks, payloads, bypasses, and CVE data.
- [ ] Persist research_results.json with source provenance.
- [ ] Test with mocked responses and a bounded live integration test.

## M3: Test-case generation

**Status:** Not started

- [ ] Define versioned test-case schemas.
- [ ] Generate tests using approved context and retrieved research.
- [ ] Include objective, prerequisites, steps, expected results, evidence, and references.
- [ ] Validate application relevance, completeness, and duplicates.
- [ ] Add human review and JSON/Markdown export.

## M4: REST and MCP interfaces

**Status:** Not started

- [ ] Define REST API contracts.
- [ ] Implement FastAPI routes using application services.
- [ ] Define MCP tools around approved application operations.
- [ ] Enforce approval gates and project isolation.
- [ ] Add authentication and audit logging appropriate to deployment.
- [ ] Add integration tests for both interfaces.

## M5: Hardening and expansion

**Status:** Not started

- [ ] Threat-model review and security testing.
- [ ] Prompt-injection and malicious-document tests.
- [ ] Evaluation dataset and regression suite.
- [ ] Improve observability and failure recovery.
- [ ] Add additional providers only when justified.
- [ ] Consider richer diagrams or a frontend only when justified.

## Immediate next steps

1. Pull the M1 CLI foundation branch into the local clone.
2. Create and inspect a sample project using orpheus init.
3. Start M1.2 with configuration and the Pydantic application-context contract.
4. Add the OpenAI/Ollama adapters only after the provider interface and structured-output contract are defined.

## Progress update rule

After each meaningful implementation:
- Update task checkboxes and milestone status.
- Record changed decisions in the decision log.
- Update architecture and diagrams if interactions change.
- Record known limitations and the next concrete task.
- Do not mark a milestone complete until its exit criteria are demonstrated.
