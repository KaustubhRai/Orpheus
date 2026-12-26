# Architecture diagrams

These Mermaid diagrams are version-controlled architecture assets. Update them whenever component boundaries or workflow interactions change. GitHub renders Mermaid in Markdown.

## 1. System context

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

## 2. High-level architecture

```mermaid
flowchart TB
    subgraph Interfaces
        CLI[CLI: initial]
        REST[REST API: later]
        MCP[MCP Server: later]
    end
    subgraph ApplicationCore[Application Core]
        Workflow[Workflow Orchestrator]
        Context[Context Service]
        Planning[Vulnerability Planning Service]
        Research[Research Service: later]
        Generation[Test Generation: later]
        Validation[Artifact Validation]
    end
    subgraph Adapters[Provider and Persistence Adapters]
        LLM[LLM Provider Interface]
        OpenAI[OpenAI Adapter]
        Ollama[Ollama Adapter]
        Intelligence[Intelligence Provider Interface: later]
        HexBrain[HexBrain Adapter: later]
        SQLite[(SQLite)]
        JSON[(JSON Artifacts)]
    end
    CLI --> Workflow
    REST -.-> Workflow
    MCP -.-> Workflow
    Workflow --> Context
    Workflow --> Planning
    Workflow -.-> Research
    Workflow -.-> Generation
    Context --> LLM
    Planning --> LLM
    LLM --> OpenAI
    LLM --> Ollama
    Workflow -.-> Intelligence
    Intelligence -.-> HexBrain
    Workflow --> Validation
    Workflow --> SQLite
    Context --> JSON
    Planning --> JSON
    Research -.-> JSON
    Generation -.-> JSON
```

## 3. First vertical-slice workflow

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

## 4. Planned repository structure

```text
orpheus/
├── README.md
├── docs/
│   ├── README.md
│   ├── project-overview.md
│   ├── architecture.md
│   ├── roadmap.md
│   ├── decisions.md
│   ├── data-models.md
│   ├── security.md
│   └── diagrams.md
├── src/
│   └── orpheus/              # Added in M1
│       ├── cli/
│       ├── core/
│       ├── engines/
│       ├── providers/
│       │   └── llm/
│       ├── schemas/
│       └── storage/
├── tests/                    # Added in M1
├── projects/                 # Runtime data, gitignored
├── pyproject.toml             # Added in M1
└── .env.example               # Added in M1
```
