# Architecture

## Architectural goals

1. Get a small end-to-end workflow running early.
2. Keep domain logic independent of the CLI and future protocols.
3. Isolate LLM provider implementations behind an interface.
4. Store canonical artifacts as readable JSON.
5. Make workflow transitions and approvals explicit.
6. Defer HexBrain, REST, MCP, and advanced orchestration until the vertical slice works.

## Implemented foundation: M1.1

The first implementation is intentionally small:

| Component | Responsibility | Status |
|---|---|---|
| Typer CLI | Command routing and user-facing help | Implemented |
| Project initialization service | Validates a project name and creates its workspace | Implemented |
| SQLite repository | Stores project metadata | Initial implementation |
| Project manifest writer | Writes project.json using a temporary file and replace | Implemented |
| Test suite | Verifies CLI, manifest, SQLite metadata, and duplicate handling | Initial tests passing |

Current command path:

1. The user invokes the Orpheus CLI.
2. Typer validates the command and options.
3. The project initialization service derives a safe project slug.
4. The service checks for an existing project.
5. It creates the project directory and project.json manifest.
6. It registers the project in the SQLite database.
7. The CLI displays the created paths.

## Planned application components

| Component | Responsibility |
|---|---|
| Workflow | Coordinates stages and enforces state transitions |
| Context service | Builds structured application context and clarification questions |
| Planning service | Proposes relevant vulnerability classes and explains why |
| LLM provider interface | Structured generation through OpenAI or Ollama adapters |
| Pydantic schemas | Validate context, clarification, and vulnerability-scope data |
| Artifact repository | Validates, reads, versions, and writes JSON artifacts |
| SQLite repository | Project metadata, workflow state, approvals, and run history |

## Later components

| Component | Responsibility |
|---|---|
| Research service | Selectively retrieves security intelligence |
| HexBrain adapter | Implements the initial intelligence-provider integration |
| Test generator | Converts approved context and research into test cases |
| REST API | Programmatic access to the same application services |
| MCP server | Exposes guarded Orpheus operations to compatible agent clients |

## First complete vertical slice

The next application workflow will include:
- CLI
- Workflow orchestration
- Context service and clarification loop
- Vulnerability planning service
- LLM provider abstraction
- OpenAI and Ollama adapters
- Pydantic schemas
- SQLite metadata and approval state
- JSON context and vulnerability-scope artifacts

Do not implement HexBrain, REST, MCP, or test execution to complete this slice.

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

Each artifact should include a schema version and project identifier. Writes should be atomic. An approval is tied to the artifact version/hash and must be invalidated if that artifact changes.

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
