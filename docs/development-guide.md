# Development Guide

## Prerequisites

- Python 3.13
- uv
- Git
- Ollama running locally with the configured model, or an OpenAI API key

## Install

```bash
uv sync --extra dev
```

## Configure Ollama

The default provider is Ollama. Install Ollama separately, start the Ollama service, then pull the configured model:

```bash
ollama pull qwen2.5:7b
```

The default endpoint is http://localhost:11434. Change it with ORPHEUS_OLLAMA_BASE_URL.

## Configure OpenAI

Copy .env.example to .env, then set:

```dotenv
ORPHEUS_LLM_PROVIDER=openai
OPENAI_API_KEY=your-key-here
ORPHEUS_OPENAI_MODEL=gpt-4.1-mini
```

Do not commit .env. The OpenAI key is read only when the OpenAI adapter is selected.

## Create a project

```bash
uv run orpheus init "Demo SaaS"
```

## Create application context

Using a file is recommended for longer descriptions:

```bash
uv run orpheus context create demo-saas --description-file ./application-notes.md
```

Or run the interview prompt:

```bash
uv run orpheus context create demo-saas
```

Inspect and approve the resulting artifact:

```bash
uv run orpheus context show demo-saas
uv run orpheus context approve demo-saas
```

Add --verbose to `context create` to print sanitized model, timing, and validation diagnostics. If an interview fails after the model has returned a draft, that draft is saved to application_context.failed.json for inspection. The next failure overwrites it.

The artifact is written to projects/demo-saas/application_context.json. If a context already exists, --force prompts before replacing it and resets any prior approval.

## Settings

All settings can be provided through environment variables or a local .env file.

| Setting | Default | Purpose |
|---|---|---|
| ORPHEUS_LLM_PROVIDER | ollama | ollama or openai |
| OPENAI_API_KEY | unset | OpenAI credential |
| ORPHEUS_OPENAI_MODEL | gpt-4.1-mini | OpenAI model |
| ORPHEUS_OLLAMA_MODEL | qwen2.5:7b | Ollama model |
| ORPHEUS_OLLAMA_BASE_URL | http://localhost:11434 | Ollama API base URL |
| ORPHEUS_OLLAMA_THINK | unset | true (slower) or false; when unset, `context create` asks. Override with --think or --no-think |
| ORPHEUS_LLM_TIMEOUT_SECONDS | 120 | Per-request timeout |
| ORPHEUS_MAX_CLARIFICATION_ROUNDS | 4 | Maximum follow-up rounds |
| ORPHEUS_MAX_QUESTIONS_PER_ROUND | 3 | Maximum questions asked per round |

## Quality checks

```bash
uv run ruff format .
uv run ruff check .
uv run pytest -v
```

## Development practices

- Keep domain logic independent of CLI and provider SDKs.
- Add or update tests with each meaningful behaviour change.
- Validate model output before writing artifacts.
- Use atomic file replacement for JSON artifacts.
- Never make live HexBrain calls in unit tests.
- Avoid dependencies without a concrete requirement.
- Update roadmap and diagrams when implementation changes the design.
