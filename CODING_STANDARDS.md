# Coding Standards

Review-time judgement calls for `0x1-nlp` (Python `>=3.10` library).

- **Pure, deterministic text transforms:** keep normalization, stopword, slang, and stemming helpers side-effect free and deterministic on identical input strings.
- **Load bundled datasets cleanly:** load CSV/JSON dictionaries lazily via `importlib.resources` / package-relative paths and cache in memory rather than re-reading disk per sentence.
- **Explicit edge-case handling:** handle empty strings, pure punctuation, mixed casing, emojis, and repeated whitespace cleanly without raising unexpected index/key errors.
- **Backward-compatible public API:** preserve existing function signatures and default parameter behavior; add regression tests under `tests/` for every new linguistic rule or dataset entry.
