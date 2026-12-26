# Architecture diagrams

These Mermaid diagrams are version-controlled architecture assets. Update them whenever component boundaries or workflow interactions change. GitHub renders Mermaid in Markdown.

## 1. Current CLI project-initialization flow

```mermaid
flowchart LR
    User[Developer]
    CLI[Typer CLI]
    Init[Project initialization service]
    DB[(SQLite metadata)]
    Manifest[project.json]
    User -->|orpheus init name| CLI
    CLI --> Init
    Init -->|register project| DB
    Init -->|write manifest| Manifest
    CLI -->|created paths| User
```

## 2. System context

```mermaid
flowchart LR
    User[Security Engineer]
    Orpheus[Orpheus CLI]
    LLM[LLM Provider: OpenAI or Ollama]
    HexBrain[HexBrain: future]
    Artifacts[(JSON Artifacts)]
    State[(SQLite State)]
    User -->|Application description and answers| Orpheus
    Orpheus <-->|Structured reasoning requests| LLM
    Orpheus --> Artifacts
    Orpheus --> State
    Orpheus -.->|Approved scope only, later milestone| HexBrain
    Orpheus -->|Reviewed context and vulnerability scope| User
```

## 3. High-level architecture

```mermaid
flowchart TB
    subgraph Interfaces
        CLI[CLI: implemented]
        REST[REST API: later]
        MCP[MCP Server: later]
    end
    subgraph ApplicationCore[Application Core]
        Workflow[Workflow Orchestrator: planned]
        Context[Context Service: planned]
        Planning[Vulnerability Planning Service: planned]
        Research[Research Service: later]
        Generation[Test Generation: later]
        Validation[Artifact Validation: planned]
    end
    subgraph Adapters[Provider and Persistence Adapters]
        LLM[LLM Provider Interface: planned]
        OpenAI[OpenAI Adapter: planned]
        Ollama[Ollama Adapter: planned]
        Intelligence[Intelligence Provider Interface: later]
        HexBrain[HexBrain Adapter: later]
        SQLite[(SQLite: initial project metadata)]
        JSON[(JSON Artifacts: project manifest)]
    end
    CLI --> Workflow
    REST -.-> Workflow
    MCP -.-> Workflow
    Workflow -.-> Context
    Workflow -.-> Planning
    Workflow -.-> Research
    Workflow -.-> Generation
    Context -.-> LLM
    Planning -.-> LLM
    LLM -.-> OpenAI
    LLM -.-> Ollama
    Workflow -.-> Intelligence
    Intelligence -.-> HexBrain
    Workflow --> Validation
    Workflow --> SQLite
    Context -.-> JSON
    Planning -.-> JSON
    Research -.-> JSON
    Generation -.-> JSON
    CLI --> SQLite
    CLI --> JSON
```

## 4. First vertical-slice workflow

```mermaid
flowchart TD
    A[Create project] --> B[Describe application]
    B --> C[Identify context gaps]
    C --> D{Clarification needed?}
    D -->|Yes| E[Ask user questions]
    E --> C
    D -->|No| F[Generate application context]
    F --> G[Validate context schema]
    G --> H{User approves context?}
    H -->|No| I[Edit context or provide more information]
    I --> C
    H -->|Yes| J[Generate vulnerability scope]
    J --> K[Validate scope and rationale]
    K --> L{User approves scope?}
    L -->|No| M[Revise scope]
    M --> J
    L -->|Yes| N[First vertical slice complete]
    N -.-> O[HexBrain research: later]
    O -.-> P[Test generation: later]
```

## 5. Repository structure

```text
orpheus/
├── README.md
├── docs/
│   ├── README.md
│   ├── project-overview.md
│   ├── product-requirements.md
│   ├── architecture.md
│   ├── roadmap.md
│   ├── decisions.md
│   ├── data-models.md
│   ├── security.md
│   ├── development-guide.md
│   └── diagrams.md
├── src/orpheus/
│   ├── __init__.py
│   ├── cli.py
│   └── storage/
│       ├── __init__.py
│       ├── database.py
│       └── projects.py
├── tests/
│   └── test_project_init.py
├── pyproject.toml
└── .gitignore

Runtime data, ignored by Git:
├── .orpheus/orpheus.db
└── projects/<project-slug>/project.json
```

The context, planning, provider, REST, and MCP modules shown in the future architecture will be added only when their milestones begin.
