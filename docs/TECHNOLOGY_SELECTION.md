# Technology selection and ADRs

All are **proposed**; none is adopted beyond what v0.1 already uses. Each needs the owner's OK before work starts.

## ADR-001 Desktop runtime: Tauri (proposed)
- Options: Tauri + Rust, Electron, Wails, stay browser-only.
- Why Tauri: small runtime, Rust for scanning/hashing, explicit capability permissions for filesystem access. Electron is simpler for a JS-only team but ships Chromium and Node with broad access.
- Cost: Rust rewrite of the scanner (today ~650 lines of Python). Alternative: keep Python as a sidecar process first, port later.
- Status: proposed.

## ADR-002 Keep three.js; add React Three Fiber only with a React migration
The current hand-written three.js layer works and is the only dependency. R3F/Drei pay off once the UI is componentised in React (M3), not before.

## ADR-003 Index store: SQLite (+ FTS5, later sqlite-vec)
Replaces CSV/JSON hand-off; enables incremental scans, fast search and an operation journal in one file.

## ADR-004 Hashing: BLAKE3 for new code, keep SHA-256 compatibility
Faster for large files; existing hash cache is SHA-256.

## ADR-005 AI is optional and local-first
Deterministic features must work with no model. Ollama or llama.cpp for local models; cloud models only with explicit opt-in per request.

## ADR-006 Orchestration: plain typed services and a small state machine
No LangGraph or similar until a workflow needs it.

## Frontend candidates (for M3)
React + TypeScript + Vite, Zustand, TanStack Virtual (long lists), Radix primitives. Motion library only where CSS transitions are not enough.
