# Feature parity

Implement every feature in `llm/` for both Codex and Claude.

For multi-step code changes, use the [evidence engine](../docs/evidence-engine.md) to
collect definitions, callers and tests before editing. Resolve gaps with direct
tools; after editing, inspect impact and run reviewed checks. Keep known-file
reads direct and never treat partial discovery or selected checks as proof.
