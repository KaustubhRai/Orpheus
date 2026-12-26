# Architecture

## Architectural goals

1. Get a small end-to-end workflow running early.
2. Keep domain logic independent of the CLI and future protocols.
3. Isolate LLM provider implementations behind an interface.
4. Store canonical artifacts as readable JSON.
5. Make workflow transitions and approvals explicit.
6. Defer HexBrain, REST, MCP, and advanced orchestration until the vertical slice works.

## Initial components

| Component | Responsibility |
|---|---|
| CLI | Commands and interactive prompts |
| Workflow | Coordinates stages and enforces state transitions |
| Context service | Builds structured application context and clarification questions |
| Planning service | Proposes relevant vulnerability classes and explains why |
| LLM provider interface | Structured generation through OpenAI or Ollama adapters |
| Artifact repository | Validates, reads, and writes JSON artifacts |
| SQLite repository | Project metadata, workflow state, approvals, and run history |

## Later components

| Component | Responsibility |
|---|---|
| Research service | Selectively retrieves security intelligence |
| HexBrain adapter | Implements the initial intelligence-provider integration |
| Test generator | Converts approved context and research into test cases |
| REST API | Programmatic access to the same application services |
| MCP server | Exposes guarded Orpheus operations to compatible agent clients |

## First vertical slice

Include only:
- CLI
- Workflow orchestration
- Context service
- Vulnerability planning service
- LLM provider abstraction
- OpenAI and Ollama adapters
- Pydantic schemas
- SQLite metadata storage
- JSON artifact storage

Do not implement HexBrain, REST, MCP, or test execution yet.

## Workflow

1. Create a project.
2. User describes the application.
3. Identify missing context and ask clarifying questions.
4. Generate and validate the application context.
5. User reviews and approves the context.
6. Generate and validate vulnerability scope.
7. User reviews and approves the scope.
8. First vertical slice is complete.

## Persistence model

SQLite stores project identity, current stage, approval state, timestamps, and run metadata. JSON files store application context, vulnerability scope, and later research/test artifacts.

Each artifact should include a schema version and project identifier. Writes should be atomic. An approval is tied to an artifact version or hash and must be invalidated if that artifact changes.

## LLM provider boundary

Domain services depend on an application-defined provider protocol, not directly on provider SDKs. Provider adapters translate common requests into provider-specific calls and return structured results. Credentials are read from environment variables and never persisted in project artifacts.

Initial providers:
- OpenAI
- Ollama

The interface should make future providers additive rather than requiring changes to domain services.

## Future REST and MCP

Both interfaces call the same application services as the CLI. They must enforce the same project isolation and approval gates. Protocol handlers must not duplicate business logic.

## Architecture constraints

- Imported documents and retrieved research are untrusted data, not instructions.
- Model output is untrusted until validated against schemas and domain rules.
- Model-generated confidence is a ranking signal, not a calibrated probability.
- Source references must never be fabricated.
- No target execution is part of the initial product.
