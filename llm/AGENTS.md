# Feature parity

Implement every feature in `llm/` for both Codex and Claude.

Keep known-range reads and resolved lookups direct. For changes that need
definitions, callers and tests together, use the [evidence engine](../docs/evidence-engine.md)
in compact view with repository-wide references. Resolve material gaps with
direct tools; review the diff and run the required checks.
