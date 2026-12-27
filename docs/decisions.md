# Architecture decision records

## ADR-001: Python 3.13
**Status:** Accepted. Use Python 3.13 for the initial implementation.

## ADR-002: CLI first
**Status:** Accepted. Build the CLI before a web frontend. It is sufficient to validate the initial workflow with less complexity.

## ADR-003: SQLite plus JSON artifacts
**Status:** Accepted. SQLite stores project metadata and workflow state where needed. JSON files are canonical, inspectable, diffable artifacts.

## ADR-004: Configurable LLM providers
**Status:** Accepted. Define an internal provider interface and initially implement OpenAI and Ollama adapters. Provider-specific SDKs stay inside adapters.

## ADR-005: Interactive workflow with approval gates
**Status:** Accepted. Advance one stage at a time and require explicit approval. Context and scope decisions influence downstream work, so approvals must be explicit and auditable.

## ADR-006: Defer HexBrain
**Status:** Accepted. Do not call HexBrain during the first vertical slice. Prove context extraction and vulnerability planning first, then integrate research selectively.

## ADR-007: REST and MCP after CLI
**Status:** Accepted. Implement both after the CLI workflow works. All interfaces reuse the same application services and enforce the same approval rules.

## ADR-008: Documentation as a maintained artifact
**Status:** Accepted. Keep roadmap, architecture, diagrams, data contracts, and decisions in version control and update them alongside implementation changes.

## ADR-009: Provider-neutral structured generation
**Status:** Accepted. Domain services call a small LLMProvider protocol that returns validated Pydantic models. The initial adapters use OpenAI's structured-output parsing helper and Ollama's JSON-Schema response format. Provider SDKs and HTTP details remain isolated from domain services.

## ADR-010: Evidence-backed facts and explicit inferences
**Status:** Accepted. Context facts must include a verbatim quote found in the supplied description or clarification answers. Interpretations without direct evidence belong in inferences, while missing details belong in unknowns. This is a guardrail, not a guarantee that an LLM cannot make semantic mistakes.

## ADR-011: Context approval bound to content hash
**Status:** Accepted. Approval records a SHA-256 hash of the context content. A content change invalidates the previous approval and requires a new explicit approval.

## ADR-012: Structured claims cite facts or inferences
**Status:** Accepted. Each structured context claim is an object with text and the ids of its supporting facts or inferences. Orpheus applies conservative word checks to fact citations and lists overstatements as "Needs confirmation" in unknowns instead of failing the interview. A fact whose quote is missing from the user's text still fails it. This changed the artifact format to 1.1; 1.0 artifacts must be rebuilt because they contain no citations.
