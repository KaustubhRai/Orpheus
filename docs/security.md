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

### Unsupported structured claims
Statements in structured fields, such as features, authentication, authorization, and security controls, cite the ids of the facts or inferences that support them. Orpheus checks each fact citation against the cited quotes only. It withdraws the citation when the quotes are unrelated, or do not state a claimed operation, exclusive permission, sensitivity classification, or token mechanism. Hedged wording such as "like CRUD" does not establish a detail. Facts are checked for the same overstatements, and an overstated fact is replaced with the user's own quoted words. Every change is listed in unknowns as "Needs confirmation", and shown again before approval.

These are word checks, not semantic proof. They do not detect every wrong claim, such as a reversed permission that reuses the quoted words. Feature names, the application name, and claims marked as inferences are not checked. Human review remains required.

### Structured output validation
Both providers return data that is validated against Pydantic models. Provider output cannot directly write arbitrary files or run commands. Malformed output fails the context operation.

### Secret handling
**Orpheus provider credentials.** The OpenAI API key is loaded from environment variables or .env, which Git ignores. Orpheus uses it to authenticate to OpenAI and does not itself add it to prompts, project manifests, context artifacts, or SQLite.

**Secrets belonging to the application under review.** Orpheus does not detect or redact secrets. A password, token, or key typed into a description or clarification answer is treated like any other text: it is sent to the selected LLM provider and saved to disk. Do not enter real credentials. Describe them instead, for example "uses a static API token".

**Descriptions and other persisted context.** The description, clarification answers, and generated drafts are sent as supplied to the selected provider. With OpenAI they leave the machine. With Ollama they go to the configured endpoint, which is local by default. They are stored in plain text in application_context.json, or application_context.failed.json after a failed interview. The projects/ directory is ignored by Git, but the files are not encrypted, and a custom --workspace location may not be ignored. The --verbose diagnostics do not include this text.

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
