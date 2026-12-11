# Agentic architecture (proposed)

Use models only where reasoning helps (classification, natural-language search, organization plans). Scanning, hashing, metadata and file operations stay deterministic.

| Role | Kind | Does | Never does |
|---|---|---|---|
| Supervisor | LLM-assisted, optional | Splits a request into tasks, gathers results, asks for approval | Touch files; bypass policy |
| Discovery | Deterministic | Scans approved roots, detects changes | Follow links outside roots |
| Classification | LLM or rules | Suggests category, tags, confidence, reason | Move files |
| Search | Hybrid | Metadata + FTS + optional vectors; explains each hit | Return paths not in the index |
| Organization | LLM or rules | Builds a move/rename plan, flags conflicts | Execute the plan |
| Duplicates | Deterministic | Hash groups, savings | Treat similarity as identity |
| Storage | Deterministic | Usage, growth, large/old files | – |
| Policy | Deterministic | Validates paths, roots, overwrite, drive, protected folders; needs approval | Defer to the model |
| Recovery | Deterministic | Journal, undo, interrupted-operation repair | – |

Workflow: request → supervisor → workers → evidence → plan → policy check → user preview → approved execution → verify → journal.

Every model output is a typed structure validated against the index (paths must exist in it). File names and contents are passed as quoted data, never as instructions. Timeouts, cancellation and at most two retries per task.
