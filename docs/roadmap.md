# Roadmap and progress

This is the project source of truth for milestone status. Update it whenever implementation work changes the current state or next steps.

## Current state

**Overall status:** M1 implementation in progress  
**Completed:** M0 documentation baseline and M1.1 CLI foundation  
**Current milestone:** M1.2, application-context workflow  
**Current focus:** Pull this branch locally, sync dependencies with uv, run checks, and perform a first live provider smoke test.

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

## M1.1: CLI and project foundation

**Status:** Complete

- [x] Initialize Python package metadata and Typer CLI.
- [x] Implement orpheus --help and orpheus --version.
- [x] Implement orpheus init <project>.
- [x] Create project directory and project.json manifest.
- [x] Store project metadata in SQLite.
- [x] Prevent duplicate project initialization and accidental overwrite.
- [x] Add tests for CLI and project initialization.

**Verification:** The user ran the command-line checks and all 7 initial tests passed.

## M1.2: Application-context workflow

**Status:** Implemented in this branch, awaiting user-side dependency/provider verification.

- [x] Add central configuration loading from environment variables and .env.
- [x] Define Pydantic schemas for application context and clarification responses.
- [x] Define a small LLM provider protocol.
- [x] Implement the OpenAI structured-output adapter.
- [x] Implement the Ollama JSON-Schema adapter.
- [x] Add provider selection through configuration.
- [x] Add interactive application description input and description-file support.
- [x] Implement a bounded clarification loop.
- [x] Generate and validate application_context.json.
- [x] Add context display and review command.
- [x] Add explicit context approval with content-hash integrity.
- [x] Add tests for provider contracts, interview flow, persistence, and approval integrity.
- [ ] Run uv sync --extra dev locally to update uv.lock for the added dependencies.
- [ ] Run Ruff and the complete test suite locally.
- [ ] Perform one real Ollama interview and inspect the generated artifact.
- [ ] Optionally perform an OpenAI smoke test if an API key is configured.

**M1.2 exit criteria:** The user can create and inspect a context artifact generated from their application description, answer clarifying questions, and explicitly approve that exact context version. M1.2 does not generate vulnerability scope yet.

## M1.3: Vulnerability planning workflow

**Status:** Not started

- [ ] Define Pydantic schemas for vulnerability scope.
- [ ] Generate vulnerability classes from approved application context.
- [ ] Require a rationale and related application features for each proposed class.
- [ ] Record assumptions, unknowns, priority, and confidence.
- [ ] Add scope display, review, and revision.
- [ ] Add explicit scope approval and version/hash tracking.
- [ ] Add unit and workflow tests for approval enforcement.
- [ ] Demonstrate the complete M1 vertical slice without HexBrain calls.

**M1 exit criteria:** A user can create a project, describe an application, answer clarifying questions, review and approve a valid context artifact, then review and approve a justified vulnerability scope. No HexBrain requests are required to complete M1.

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

1. Fetch and switch to feature/m1-2-application-context.
2. Run uv sync --extra dev and check uv.lock changes.
3. Run Ruff and all tests.
4. Configure Ollama and run the first context interview.
5. Inspect and approve the generated context artifact.
6. Record local verification, then begin M1.3.

## Progress update rule

After each meaningful implementation:
- Update task checkboxes and milestone status.
- Record changed decisions in the decision log.
- Update architecture and diagrams if interactions change.
- Record known limitations and the next concrete task.
- Do not mark a milestone complete until its exit criteria are demonstrated.
