# Development Guide

## Prerequisites

- Python 3.13
- Git
- OpenAI API key when using the OpenAI provider in a later increment, or a local Ollama installation when using Ollama

## Clone and install

```bash
git clone https://github.com/KaustubhRai/Orpheus.git
cd Orpheus
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Verify the CLI

```bash
orpheus --help
orpheus --version
```

## Create a project

```bash
orpheus init "Example SaaS"
```

By default, this creates a project manifest at projects/example-saas/project.json and a local metadata database at .orpheus/orpheus.db. Both runtime locations are ignored by Git.

Custom locations can be supplied:

```bash
orpheus init "Example SaaS" --workspace ./assessment-projects --database ./state/orpheus.db
```

The command refuses to overwrite an existing project directory or register a duplicate project slug.

## Run tests

```bash
pytest -q
ruff check .
```

## Configuration

The initial CLI foundation does not call an LLM yet. OpenAI/Ollama configuration will be added with the context workflow, and credentials must be read from environment variables rather than committed files.

Never commit .env. Keep .env.example limited to placeholder variable names and non-secret defaults.

## Development practices

- Keep domain logic independent from CLI and provider SDKs.
- Add or update tests with each meaningful behaviour change.
- Validate persisted artifacts before writing.
- Use atomic file replacement for JSON artifacts.
- Do not make live HexBrain calls in unit tests.
- Avoid dependencies without a concrete requirement.
- Update the roadmap and diagrams when implementation changes the design.
