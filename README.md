# Orpheus

**Know the application. Find what to break.**

Orpheus is an application-aware security research assistant. It studies an application's architecture, APIs, workflows, and business logic to determine what deserves to be tested. It connects relevant security research to the application's actual context and produces structured, actionable test cases.

The project is being built incrementally. The first product milestone is a CLI workflow that turns an application description into a reviewed application context and a justified vulnerability scope. HexBrain integration and test-case generation come later.

## Current status

M1.1 provides a working CLI and project initialization. M1.2 adds interactive application-context discovery, configurable OpenAI/Ollama providers, JSON artifact review, and approval tracking. See the [roadmap](docs/roadmap.md) for current progress and remaining verification.

## Quick start

Requires Python 3.13 and uv.

```bash
uv sync --extra dev
uv run orpheus --help
uv run orpheus init "Demo SaaS"
```

## Configure the LLM

Copy .env.example to .env and choose a provider:

```dotenv
ORPHEUS_LLM_PROVIDER=ollama
ORPHEUS_OLLAMA_MODEL=qwen2.5:7b
ORPHEUS_OLLAMA_BASE_URL=http://localhost:11434
```

For OpenAI, set ORPHEUS_LLM_PROVIDER=openai, provide OPENAI_API_KEY, and optionally set ORPHEUS_OPENAI_MODEL.

The initial context workflow uses Ollama by default. No HexBrain requests are made in M1.

## Build application context

```bash
uv run orpheus context create demo-saas --description-file ./application-notes.md
uv run orpheus context show demo-saas
uv run orpheus context approve demo-saas
```

The context artifact is stored at projects/demo-saas/application_context.json. The project database and generated project data are local runtime state and ignored by Git.

## Documentation

Start at [the documentation index](docs/README.md). Architecture, data contracts, security considerations, and Mermaid diagrams are maintained alongside the code.
