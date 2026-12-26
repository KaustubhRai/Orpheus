# Orpheus

**Know the application. Find what to break.**

Orpheus is an application-aware security research assistant. It studies an application's architecture, APIs, workflows, and business logic to determine what deserves to be tested. It connects relevant security research to the application's actual context and produces structured, actionable test cases.

The project is being built incrementally. The first complete product milestone is a CLI workflow that turns an application description into a reviewed application context and a justified vulnerability scope. HexBrain integration and test-case generation come later.

## Initial technical direction

- Python 3.13
- CLI first, using Typer and Rich
- Pydantic for structured data contracts
- SQLite for project metadata and workflow state
- JSON files as canonical project artifacts
- Configurable LLM provider interface, initially OpenAI and Ollama
- Interactive workflow with explicit approval gates
- HexBrain as the first external security-intelligence source
- REST API and MCP planned after the initial CLI workflow

## Quick start

Requires Python 3.13.

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
orpheus --help
orpheus init "Example SaaS"
```

By default, project manifests are created under projects/ and SQLite metadata is stored in .orpheus/orpheus.db. Both are local runtime state and ignored by Git.

## Documentation

Start at [the documentation index](docs/README.md). The [roadmap](docs/roadmap.md) is the source of truth for current progress and the next tasks.

## Current status

The M1 CLI foundation is implemented on the feature/m1-cli-foundation branch. It provides CLI help/version, project initialization, a SQLite project record, and a JSON project manifest. The interactive application-context and vulnerability-planning workflow is the next implementation increment.
