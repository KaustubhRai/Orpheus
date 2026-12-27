# Data models

JSON files are canonical project artifacts. Each artifact is schema-versioned and tied to a project. Preserve provenance and keep facts, inferences, and unknowns distinct.

## application_context.json

The M1.2 context artifact includes:

- schema_version, project_id, and project_name
- created_at and updated_at
- original_description
- clarification_answers, each retaining the question, why it matters, and the user's answer
- context.application, including summary, type, deployment model, technologies, and features
- context.authentication and context.authorization
- business logic, integrations, trust boundaries, and security controls
- context.facts, each with an id and a verbatim evidence_quote
- context.inferences, each with an id, rationale and a confidence estimate
- context.unknowns, including any "Needs confirmation" entries added by Orpheus
- unresolved_questions when the configured clarification-round limit is reached
- review_status and optional approval metadata

Structured statements are objects with text and sources. Sources that are all fact ids mean the claim is backed by quotes, any inference id means it is inferred, and an empty list means it is not established.

Illustrative shape:

```json
{
  "schema_version": "1.1",
  "project_id": "project-uuid",
  "project_name": "Demo SaaS",
  "original_description": "A SaaS application that uses OAuth.",
  "context": {
    "application": {
      "name": "unknown",
      "summary": {"text": "A SaaS application.", "sources": ["F1"]},
      "application_type": {"text": "unknown", "sources": []},
      "deployment_model": {"text": "unknown", "sources": []},
      "technologies": [],
      "features": []
    },
    "authentication": {
      "description": {"text": "unknown", "sources": []},
      "methods": [{"text": "OAuth", "sources": ["F2"]}],
      "session_management": {"text": "unknown", "sources": []},
      "multi_factor_authentication": {"text": "unknown", "sources": []}
    },
    "authorization": {
      "description": {"text": "unknown", "sources": []},
      "model": {"text": "unknown", "sources": []},
      "roles": [],
      "access_boundaries": [],
      "privileged_operations": []
    },
    "business_logic": [],
    "integrations": [],
    "trust_boundaries": [],
    "security_controls": [],
    "facts": [
      {
        "id": "F1",
        "statement": "The application is a SaaS application.",
        "evidence_quote": "A SaaS application"
      },
      {
        "id": "F2",
        "statement": "The application uses OAuth.",
        "evidence_quote": "uses OAuth"
      }
    ],
    "inferences": [],
    "unknowns": []
  },
  "review_status": "pending_review",
  "approval": null
}
```

The actual artifact also includes timestamps and clarification metadata. It is validated with Pydantic before persistence.

## Approval integrity

Approval metadata contains the timestamp and SHA-256 content hash. The hash is computed from canonical JSON excluding mutable approval fields. If context content is edited after approval, its current hash no longer matches, and Orpheus treats the approval as invalid.

## Future vulnerability_scope.json

Each proposed class should explain applicability, related features, assumptions, unknowns, and priority. It will be generated only from an approved application context.

## Future research_results.json

Research records should preserve provider, source identifier, source URL when available, retrieval time, source type, and normalized content. Retaining full raw provider responses is subject to provider terms.

## Future test_cases.json

A test case should include stable ID, title, vulnerability class, priority, feature, objective, preconditions, steps, expected result, evidence, supporting references, execution status, actual result, and notes.

## SQLite responsibilities

SQLite currently stores project metadata. Additional workflow, approval, run-history, or artifact-index tables should be introduced only when the implementation needs those queries or consistency guarantees.
