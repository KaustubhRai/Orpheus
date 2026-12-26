# Architecture decision records

Record decisions and their rationale here. Add new decisions rather than silently changing established choices.

## ADR-001: Python 3.13

**Status:** Accepted

Use Python 3.13 for the initial implementation. Validate dependency compatibility during project setup.

## ADR-002: CLI first

**Status:** Accepted

Build the CLI before a web frontend. It is sufficient to validate the initial workflow with less complexity.

## ADR-003: SQLite plus JSON artifacts

**Status:** Accepted

SQLite stores project metadata and workflow state. JSON files are canonical artifacts because they are inspectable, diffable, portable, and easy to process.

## ADR-004: Configurable LLM providers

**Status:** Accepted

Define an internal provider interface and initially implement OpenAI and Ollama adapters. Provider-specific SDKs stay inside adapters.

## ADR-005: Interactive workflow with approval gates

**Status:** Accepted

Advance one stage at a time and require explicit approval. Context and scope decisions influence downstream work, so approvals must be explicit and auditable.

## ADR-006: Defer HexBrain

**Status:** Accepted

Do not call HexBrain during the first vertical slice. Prove context extraction and vulnerability planning first, then integrate research selectively.

## ADR-007: REST and MCP after CLI

**Status:** Accepted

Implement both after the CLI workflow works. All interfaces reuse the same application services and enforce the same approval rules.

## ADR-008: Documentation as a maintained project artifact

**Status:** Accepted

Keep roadmap, architecture, diagrams, data contracts, and decisions in version control. Update them alongside implementation changes.
