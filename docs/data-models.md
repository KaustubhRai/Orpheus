# Data models

The initial contracts are deliberately small. Refine them alongside implementation and add schema versioning from the first persisted artifact.

## Artifact conventions

- JSON files are canonical project artifacts.
- Include schema_version, project_id, and timestamps.
- Preserve provenance for user input and imported sources.
- Keep facts, inferences, and unknowns distinct.
- Never fabricate source identifiers or URLs.
- Model confidence is a ranking signal, not a calibrated probability.

## application_context.json

Conceptual initial shape:

```json
{
  "schema_version": "1.0",
  "project_id": "example-app",
  "updated_at": "2026-12-27T00:00:00Z",
  "application": {
    "name": "Example SaaS",
    "description": "Multi-tenant project management platform",
    "application_type": "web_application",
    "technologies": [],
    "features": []
  },
  "authentication": {},
  "authorization": {},
  "business_logic": [],
  "trust_boundaries": [],
  "security_controls": [],
  "facts": [],
  "inferences": [],
  "unknowns": [],
  "sources": []
}
```

## vulnerability_scope.json

Each proposed class should explain applicability, related features, and uncertainty.

```json
{
  "schema_version": "1.0",
  "project_id": "example-app",
  "status": "pending_approval",
  "vulnerability_classes": [
    {
      "id": "access-control",
      "name": "Broken Access Control",
      "priority": "high",
      "confidence": 0.8,
      "rationale": "The application exposes tenant-scoped resources.",
      "related_features": ["project sharing"],
      "assumptions": [],
      "unknowns": []
    }
  ]
}
```

## Future research_results.json

Research records should preserve provider, source identifier, source URL when available, retrieval time, source type, and normalized content. Retaining full raw provider responses is subject to provider terms and should not be assumed by default.

## Future test_cases.json

A test case should include:
- Stable ID and title
- Vulnerability class and priority
- Application feature and objective
- Preconditions and required test identities
- Safe, explicit execution steps
- Expected result
- Evidence to collect
- Supporting research references
- Execution status, actual result, and notes

## SQLite responsibilities

SQLite stores relational metadata and workflow operations, not canonical artifact bodies. Initial tables to consider:
- projects
- workflow_runs
- approvals
- artifact_index

Avoid adding tables until a real query or consistency requirement needs them.
