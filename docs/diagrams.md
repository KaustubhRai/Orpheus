# Architecture diagrams

These Mermaid diagrams are version-controlled architecture assets. Update them whenever component boundaries or workflow interactions change. GitHub renders Mermaid in Markdown.

## 1. System context

```mermaid
flowchart LR
    User[Security Engineer]
    CLI[Orpheus CLI]
    Context[Context Interview Service]
    LLM[LLM Provider Interface]
    OpenAI[OpenAI API]
    Ollama[Ollama Local API]
    JSON[(application_context.json)]
    SQLite[(SQLite Project Metadata)]
    HexBrain[HexBrain: future]

    User -->|Description and answers| CLI
    CLI --> Context
    Context --> LLM
    LLM --> OpenAI
    LLM --> Ollama
    Context -->|Pending review / approved context| JSON
    CLI --> SQLite
    CLI -->|Show and approve| User
    CLI -.->|Approved scope, future milestone| HexBrain
```

## 2. Current M1.2 component architecture

```mermaid
flowchart TB
    subgraph Interface
        CLI[Typer CLI]
    end
    subgraph Application
        ContextCommands[context create / show / approve]
        Interview[Context Interview Service]
        Schemas[Pydantic Context Contracts]
        ArtifactStore[Context Artifact Store]
    end
    subgraph Providers
        Protocol[LLMProvider Protocol]
        OpenAIAdapter[OpenAI Adapter]
        OllamaAdapter[Ollama Adapter]
    end
    subgraph ConfigurationAndStorage
        Settings[Settings: environment / .env]
        ProjectStore[(SQLite Project Metadata)]
        ContextFile[(application_context.json)]
    end
    CLI --> ContextCommands
    CLI --> ProjectStore
    ContextCommands --> Settings
    ContextCommands --> Interview
    Interview --> Protocol
    Protocol --> OpenAIAdapter
    Protocol --> OllamaAdapter
    Interview --> Schemas
    ContextCommands --> ArtifactStore
    ArtifactStore --> Schemas
    ArtifactStore --> ContextFile
```

## 3. Context interview and approval lifecycle

```mermaid
flowchart TD
    A[Create project] --> B[Provide application description]
    B --> C[Build interview prompt]
    C --> D[LLM returns structured context and questions]
    D --> E{Material questions remain?}
    E -->|Yes| F[Ask user and record answers]
    F --> G{Clarification limit reached?}
    G -->|No| C
    G -->|Yes| H[Keep unanswered items as unknowns]
    E -->|No| I[Validate fact evidence quotes]
    H --> I
    I --> P[Check structured claims against cited facts]
    P --> J[Write pending-review context JSON]
    J --> K[User inspects context]
    K --> L{User approves exact version?}
    L -->|No| M[Revise or regenerate context]
    M --> C
    L -->|Yes| N[Record approval timestamp and SHA-256]
    N --> O[Context approved]
    O -.-> Q[Vulnerability planning: M1.3]
```

## 4. Future system architecture

```mermaid
flowchart TB
    subgraph Interfaces
        CLI[CLI: initial]
        REST[REST API: later]
        MCP[MCP Server: later]
    end
    subgraph Core
        Workflow[Workflow Orchestrator]
        Context[Context Service]
        Planning[Vulnerability Planning Service]
        Research[Research Service]
        Generation[Test Generation]
        Validation[Artifact Validation]
    end
    subgraph Adapters
        LLM[LLM Provider Interface]
        OpenAI[OpenAI]
        Ollama[Ollama]
        Intelligence[Intelligence Provider Interface]
        HexBrain[HexBrain]
        SQLite[(SQLite)]
        JSON[(JSON Artifacts)]
    end
    CLI --> Workflow
    REST -.-> Workflow
    MCP -.-> Workflow
    Workflow --> Context
    Workflow --> Planning
    Workflow --> Research
    Workflow --> Generation
    Context --> LLM
    Planning --> LLM
    LLM --> OpenAI
    LLM --> Ollama
    Research --> Intelligence
    Intelligence --> HexBrain
    Workflow --> Validation
    Workflow --> SQLite
    Context --> JSON
    Planning --> JSON
    Research --> JSON
    Generation --> JSON
```

## 5. Current repository structure

```text
orpheus/
├── README.md
├── .env.example
├── pyproject.toml
├── .python-version
├── uv.lock
├── docs/
├── src/orpheus/
│   ├── __init__.py
│   ├── cli.py
│   ├── config/
│   │   └── settings.py
│   ├── engines/
│   │   └── context.py
│   ├── providers/llm/
│   │   ├── base.py
│   │   ├── factory.py
│   │   ├── openai_provider.py
│   │   └── ollama_provider.py
│   ├── schemas/
│   │   └── context.py
│   └── storage/
│       ├── database.py
│       ├── projects.py
│       └── contexts.py
└── tests/
    ├── test_project_init.py
    ├── test_settings.py
    ├── test_llm_providers.py
    ├── test_context_workflow.py
    └── test_context_cli.py

Runtime data (.orpheus/ and projects/) remains local and gitignored.
