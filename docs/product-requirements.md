# Product Requirements

## Functional requirements

### Project management
- FR-001: A user can create a named assessment project.
- FR-002: Project data and workflow state are isolated by project.
- FR-003: A user can inspect the current project stage and its artifacts.

### Application context
- FR-010: A user can describe an application interactively.
- FR-011: A user can import supported documentation and API specifications in a later increment.
- FR-012: The system can ask clarifying questions when material context is missing.
- FR-013: The system produces structured application context.
- FR-014: The context differentiates confirmed facts, extracted facts, inferences, and unknowns.
- FR-015: A user can review, edit, and approve the application context.

### Vulnerability planning
- FR-020: The system proposes vulnerability classes based on approved context.
- FR-021: Each proposed class includes rationale, related features, priority, and confidence.
- FR-022: The system identifies missing information and assumptions that affect relevance.
- FR-023: A user can review and approve the vulnerability scope.
- FR-024: The approved scope is versioned and auditable.

### Security research, later milestone
- FR-030: The system retrieves relevant research from HexBrain only after scope approval.
- FR-031: Retrieved items retain source identifiers, source URLs where available, and retrieval metadata.
- FR-032: Retrieval observes provider quotas, timeouts, retries, and caching rules.

### Test generation, later milestone
- FR-040: The system generates application-specific test cases from approved context and research.
- FR-041: A test case contains objective, prerequisites, steps, expected result, evidence, and references.
- FR-042: A user can review and export generated test cases.
- FR-043: Test cases remain unexecuted until a human records execution results.

## Non-functional requirements

- Python 3.13 and CLI-first.
- Initial LLM providers: OpenAI and Ollama behind a provider interface.
- Pydantic validates structured model output when context generation is implemented.
- SQLite stores project metadata and workflow state.
- JSON files are the canonical project artifacts.
- Secrets are not committed or written to logs.
- Workflow transitions and approvals are auditable.
- The initial product does not execute tests against targets.

## First vertical-slice acceptance criteria

1. Install in a Python 3.13 environment.
2. Invoke the CLI and create a project.
3. Provide an application description.
4. Ask useful clarifying questions.
5. Produce a schema-valid application context.
6. Review and approve the context.
7. Produce a vulnerability scope with rationale for each class.
8. Review and approve the scope.
9. Make no HexBrain requests during this milestone.
10. Test schema validation and approval enforcement.
