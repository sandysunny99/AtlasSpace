# Target architecture (proposed, not built)

Agents propose; a deterministic policy engine validates; a native service executes approved operations.

```mermaid
flowchart LR
  UI[Desktop UI\nReact + three.js] <-->|typed IPC| CORE[Native core\nscan, hash, watch, move]
  CORE --> DB[(SQLite\nmetadata, FTS5, vectors, journal)]
  UI --> SUP[Supervisor]
  SUP --> W1[Discovery] & W2[Classification] & W3[Search] & W4[Organization] & W5[Duplicates]
  W1 & W2 & W3 & W4 & W5 --> DB
  W4 -->|plan| POL[Policy engine\ndeterministic]
  POL -->|preview| UI
  UI -->|approve| POL
  POL -->|execute| CORE
  CORE --> J[(Operation journal\nundo)]
  LLM[Local model, optional\nOllama / llama.cpp] -.-> W2 & W3 & W4
```

Principles: works offline and without a model; every write goes Plan → Validate → Preview → Approve → Execute → Verify → Journal → Recover; the model never calls the filesystem directly.

Decisions and their trade-offs: [TECHNOLOGY_SELECTION.md](TECHNOLOGY_SELECTION.md). Agents: [AGENTIC_ARCHITECTURE.md](AGENTIC_ARCHITECTURE.md).
