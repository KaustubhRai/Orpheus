# Security considerations

## Scope boundary

The initial product researches and plans tests. It does not scan, exploit, or send requests to target applications. Future execution capability requires a separate design, explicit authorization, and safety review.

## Assets and trust boundaries

Assets include LLM credentials, imported application documentation, context and assumptions, retrieved security research, generated test cases, and approval history. Trust boundaries include user input, file parsing, external LLM providers, future HexBrain access, future REST/MCP clients, and local project storage.

## M1.2 controls

### Prompt injection in application descriptions
The application description and clarification answers are untrusted data. They are supplied as data fields, not instructions. The context system prompt explicitly tells the model to ignore embedded attempts to change its role, reveal prompts, invoke tools, or bypass review.

### Unsupported factual claims
The model must include a verbatim evidence quote for every item classified as a fact. Orpheus checks that each quote appears in the original description or a clarification answer. Unsupported facts are rejected instead of silently accepted. Interpretations belong in the separate inferences list.

The project name is an administrative label. It is not sent to the LLM and is not accepted as evidence.

When evidence validation fails, or a provider fails after the first round, the last draft and the user's answers are saved to application_context.failed.json. This file contains application details, is never loaded as a context, and cannot be approved.

This exact-quote check is a provenance guardrail, not a guarantee against every semantic mistake. Human review remains required.

### Structured output validation
Both providers return data that is validated against Pydantic models. Provider output cannot directly write arbitrary files or run commands. Malformed output fails the context operation.

### Secret handling
Credentials are loaded from environment variables or .env. The .env file is ignored by Git. API keys are not stored in project manifests, context artifacts, SQLite, or prompts.

### Approval integrity
Context approval records a SHA-256 fingerprint of the approved content. Any later content change invalidates the approval. The user must inspect and approve the new version.

### Local LLM endpoint
Ollama is configured to use localhost by default. The endpoint can be overridden by the user. Do not expose Ollama to an untrusted network without separately securing that service.

## Later controls

- Treat imported documents and retrieved reports as untrusted data.
- Validate file type and size, and use safe parsers.
- Prevent SSRF if URL ingestion is introduced.
- Store retrieved payloads as inert strings. Never execute them in the initial product.
- Use HexBrain request budgets, caching, deduplication, timeouts, bounded concurrency, and backoff.
- Ensure REST and MCP cannot bypass approval gates or project isolation.
