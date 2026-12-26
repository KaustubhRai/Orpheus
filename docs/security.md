# Security considerations

## Scope boundary

The initial product researches and plans tests. It does not scan, exploit, or send requests to target applications. Any future execution capability requires a separate design, explicit authorization model, and safety review.

## Assets

- LLM provider credentials
- Future HexBrain API credentials
- Application documentation and API specifications
- Application context and security assumptions
- Retrieved security research
- Generated test cases and assessment notes
- Project metadata and approval history

## Trust boundaries

- User input to Orpheus
- Imported files to parsers and extraction logic
- Orpheus to external LLM providers
- Orpheus to HexBrain in a later milestone
- Future REST/MCP clients to application services
- One local project to another project

## Threats and controls

### Prompt injection in documents and reports
Treat imported content and retrieved research as untrusted data. Delimit it from system instructions. Document text cannot change tool permissions, approval state, or application policy.

### Malicious or malformed files
Validate file type and size, use safe parsers, avoid executing content, and isolate any future document conversion process.

### Secret exposure
Load credentials from environment variables or a dedicated secret manager. Never commit .env, print secrets, or include credentials in project artifacts and logs. Commit placeholder names only in .env.example.

### Model output errors
Treat model output as untrusted. Validate against Pydantic schemas and domain invariants. Require human review at approval gates. Model-generated confidence is not calibrated probability.

### Cross-project data leakage
Resolve artifact paths from validated project identifiers and prevent path traversal. Keep project repositories isolated.

### SSRF through future URL ingestion
Restrict schemes, validate DNS and resolved IP addresses, block loopback/private/link-local/metadata destinations unless explicitly and safely supported, and revalidate redirects.

### Dangerous research payloads
Store payloads as inert strings. Never execute retrieved payloads or run generated tests automatically in the initial product.

### Quota exhaustion and denial of service
For HexBrain integration, use request budgets, caching, deduplication, timeouts, bounded concurrency, and backoff on rate limits.

## Auditability

Record workflow transitions, artifact versions, approval decisions, provider/model identifiers, and external source references. Redact secrets and avoid logging sensitive application data unnecessarily.

## Initial secure defaults

- No automatic target execution.
- No arbitrary shell tool exposed to the LLM.
- No unrestricted URL fetcher.
- No REST/MCP approval bypass.
- No credentials in project JSON.
