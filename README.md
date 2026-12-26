# Orpheus

**Know the application. Find what to break.**

Orpheus is an application-aware security research assistant. It studies an application's architecture, APIs, workflows, and business logic to determine what deserves to be tested. It connects relevant security research to the application's actual context and produces structured, actionable test cases.

The project is being built incrementally. The first milestone is a working CLI workflow that turns an application description into a reviewed application context and a justified vulnerability scope. HexBrain integration and test-case generation come later.

## Initial technical direction

- Python 3.13
- CLI first, using Typer and Rich
- Pydantic for data contracts
- SQLite for project metadata and workflow state
- JSON files as canonical project artifacts
- Configurable LLM provider interface, initially OpenAI and Ollama
- Interactive workflow with explicit approval gates
- HexBrain as the first external security-intelligence source
- REST API and MCP planned after the initial CLI workflow

## Documentation

Start at [the documentation index](docs/README.md).

## Current status

The initial documentation and architecture baseline has been committed. Review and refinement remain part of M0. The application runtime and HexBrain integration are not implemented yet.
