# Roadmap and progress

This is the project source of truth for milestone status. Update it whenever implementation work changes the current state or next steps.

## Current state

**Overall status:** Documentation baseline in progress  
**Current milestone:** M0, project foundation and documentation  
**Current focus:** Review this documentation baseline, then begin the first runnable slice.

## M0: Project foundation and documentation

**Status:** In progress

- [x] Confirm product direction and initial scope.
- [x] Confirm Python 3.13.
- [x] Confirm CLI-first interface.
- [x] Confirm SQLite plus JSON artifacts.
- [x] Confirm interactive workflow with approval gates.
- [x] Confirm OpenAI and Ollama as initial LLM providers.
- [x] Establish documentation index and core project documents.
- [x] Create architecture diagrams in Mermaid source.
- [ ] Review documentation for gaps and consistency.
- [ ] Finalize developer setup conventions.
- [x] Commit the documentation baseline.

**Exit criteria:** Purpose, first milestone, architecture, diagrams, data contracts, security boundaries, and setup expectations are documented.

## M1: First working vertical slice

**Status:** Not started

- [ ] Initialize Python 3.13 project and pyproject.toml.
- [ ] Add CLI entry point and orpheus --help.
- [ ] Add configuration loading and .env.example.
- [ ] Add Pydantic schemas for application context and vulnerability scope.
- [ ] Add SQLite project/workflow metadata repository.
- [ ] Add JSON artifact repository with atomic writes.
- [ ] Define the LLM provider protocol.
- [ ] Implement OpenAI provider.
- [ ] Implement Ollama provider.
- [ ] Implement interactive application discovery.
- [ ] Implement clarification loop.
- [ ] Generate and validate application context.
- [ ] Add context review and approval.
- [ ] Generate justified vulnerability scope.
- [ ] Add scope review and approval.
- [ ] Add unit and workflow tests.
- [ ] Demonstrate the full flow without HexBrain calls.

**Exit criteria:** A user can create a project, describe an application, answer clarifying questions, review and approve a valid context artifact, then review and approve a justified vulnerability scope.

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

1. Review this documentation baseline.
2. Finalize the smallest Python package layout and developer setup.
3. Implement the first CLI command and project initialization.
4. Make orpheus --help and orpheus init <project> work before adding LLM calls.

## Progress update rule

After each meaningful implementation change:
- Update task checkboxes and milestone status.
- Record changed decisions in the decision log.
- Update architecture and diagrams if interactions change.
- Record known limitations and the next concrete task.
- Do not mark a milestone complete until its exit criteria are demonstrated.
