# Product Requirements

## Functional requirements

### Project management
- FR-001: A user can create a named assessment project.
- FR-002: Project data and workflow state are isolated by project.
- FR-003: A user can inspect the current project stage and artifacts.

### Application context (M1.2)
- FR-010: A user can describe an application interactively or provide a Markdown/text description file.
- FR-011: The system asks clarifying questions when material information is missing.
- FR-012: The clarification loop has configurable limits.
- FR-013: The system produces a structured application context.
- FR-014: The context separates evidence-backed facts, inferences, and unknowns.
- FR-015: Each fact includes a verbatim evidence quote checked against user-supplied text.
- FR-019: Structured context claims cite supporting facts or inferences; unsupported claims are marked for confirmation.
- FR-016: A user can display and review the generated context.
- FR-017: A user can explicitly approve the context.
- FR-018: Approval is bound to the context content hash and becomes invalid after content changes.

### Vulnerability planning (M1.3)
- FR-020: The system proposes vulnerability classes based on approved context.
- FR-021: Each proposed class includes rationale, related features, priority, and confidence.
- FR-022: The system identifies assumptions and unresolved information.
- FR-023: A user can review, revise, and approve the vulnerability scope.

### Security research (later milestone)
- FR-030: Retrieve HexBrain research only after scope approval.
- FR-031: Preserve source identifiers, source URLs where available, and retrieval metadata.
- FR-032: Respect provider quotas, timeouts, retries, and caching.

### Test generation (later milestone)
- FR-040: Generate application-specific tests from approved context and retrieved research.
- FR-041: Include objective, prerequisites, steps, expected result, evidence, and references.
- FR-042: Review and export tests.
- FR-043: Keep tests marked unexecuted until a human records execution results.

## Non-functional requirements

- Python 3.13 and CLI-first.
- Initial LLM providers: OpenAI and Ollama behind a provider interface.
- Pydantic validates structured model output.
- SQLite stores project metadata; JSON files are canonical artifacts.
- Orpheus provider credentials are not committed, logged, or stored in project artifacts. User-supplied text is stored as supplied, without secret redaction.
- Workflow transitions and approvals are auditable.
- The initial product does not execute tests against targets.

## M1 first vertical-slice acceptance criteria

1. Install in a Python 3.13 environment using uv.
2. Invoke CLI and create a project.
3. Provide an application description.
4. Ask useful clarifying questions.
5. Produce a schema-valid application context.
6. Review and approve the context.
7. Produce a justified vulnerability scope in M1.3.
8. Review and approve the scope.
9. Make no HexBrain requests during M1.
10. Test schema validation and approval enforcement.
