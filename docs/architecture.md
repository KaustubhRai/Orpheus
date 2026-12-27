# Architecture

## Architectural goals

1. Get a small end-to-end workflow running early.
2. Keep domain logic independent of the CLI and future protocols.
3. Isolate LLM provider implementations behind an interface.
4. Store canonical artifacts as readable JSON.
5. Make workflow transitions and approvals explicit.
6. Defer HexBrain, REST, MCP, and advanced orchestration until the vertical slice works.

## Implemented foundation: M1.1

| Component | Responsibility | Status |
|---|---|---|
| Typer CLI | Command routing and user-facing help | Implemented |
| Project initialization service | Validates project name and creates workspace | Implemented |
| SQLite repository | Stores project metadata | Initial implementation |
| Project manifest writer | Writes project.json atomically | Implemented |
| Tests | CLI, manifest, SQLite metadata, duplicate handling | Implemented |

## M1.2: application-context discovery

| Component | Responsibility | Status |
|---|---|---|
| Settings | Load provider/model/timeout/interview settings from environment and .env | Implemented |
| Pydantic context contracts | Validate application context, facts, inferences, unknowns, and interview responses | Implemented |
| LLMProvider protocol | Provider-neutral structured response contract | Implemented |
| OpenAI adapter | Pydantic structured output through Chat Completions parse helper | Implemented |
| Ollama adapter | Schema-constrained JSON through local /api/chat | Implemented |
| Context interview service | Ask material clarifying questions and produce a context draft | Implemented |
| Context artifact storage | Atomic JSON writes and schema validation | Implemented |
| Approval integrity | SHA-256 fingerprint ties approval to the exact context content | Implemented |

## Current workflow

1. Create a project with `orpheus init`.
2. Supply an application description, either interactively or through a Markdown/text file.
3. The context service sends the description to the configured LLM as untrusted data.
4. The LLM returns a structured draft and, when needed, clarifying questions.
5. The CLI collects answers and repeats the analysis, subject to a configured round limit.
6. Orpheus validates fact evidence quotes against the supplied description and answers.
7. Orpheus checks that structured claims are supported by the facts they cite, and marks the rest for confirmation.
8. Orpheus writes application_context.json with pending_review status.
9. The user inspects it with `orpheus context show`.
10. The user explicitly approves it with `orpheus context approve`.

## First complete vertical slice, still in progress

M1.2 provides the context half of the vertical slice. M1.3 will use an approved context to produce a justified vulnerability scope, then add scope review and approval. HexBrain remains deferred until the M1 vertical slice works end-to-end.

## Persistence

SQLite currently stores project identity and project metadata. JSON files are canonical context and future research/test artifacts. Approval metadata is stored with the context artifact and is tied to a SHA-256 hash of its content, excluding approval metadata itself. Any context content change invalidates the previous approval.

## LLM provider boundary

Domain services depend on an application-defined provider protocol, not directly on provider SDKs. Provider adapters translate common requests into provider-specific calls and return Pydantic models. Credentials are read from environment variables and never persisted in project artifacts.

Initial providers:
- OpenAI, using the SDK's Pydantic structured-output parsing helper.
- Ollama, using the /api/chat endpoint with a JSON Schema in format.

## Later components

| Component | Responsibility |
|---|---|
| Vulnerability planning service | Proposes relevant vulnerability classes from approved context |
| Research service | Selectively retrieves security intelligence |
| HexBrain adapter | Implements the initial intelligence-provider integration |
| Test generator | Converts approved context and research into test cases |
| REST API | Programmatic access to the same application services |
| MCP server | Exposes guarded Orpheus operations to compatible agent clients |

## Architecture constraints

- Imported documents and retrieved research are untrusted data, not instructions.
- Model output is untrusted until validated against schemas and domain rules.
- A fact in the context must carry an evidence quote present in user-provided input.
- Model-generated confidence is a ranking signal, not a calibrated probability.
- Source references must never be fabricated.
- No target execution is part of the initial product.
