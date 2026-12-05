# Contract — AI Usage Entry

**Artifact**: `Docs/ai-usage/M5.md`
**Consumers**: course grading, report AI declaration, `AGENTS.md` audit.

## Entry format

Each session appends one entry with exactly these three sections, in order:

```markdown
## Entry N

### Date
2026-12-01

### Tool
OpenCode — AI coding assistant (DeepSeek V4.1 Flash)

### Prompt
Write the §1.1.2 core-method subsection covering definitions, Lemmas 1–2,
complexity, and the CLARANS comparison; cite the paper.
```

## Rules

1. `N` increments by one per session, starting at 1.
2. `Date` is ISO `YYYY-MM-DD` and is not in the future.
3. `Tool` names the product and, where known, the model or voice.
4. `Prompt` is a concise summary of the actual request and its purpose — not a placeholder.
5. Text-to-speech generation is its own entry with a `TTS`-identifying `Tool`.
6. The report table in `Report/sections/05_ai_use.typ` must list every distinct tool used, its purpose, and the owning member, with no `TBD` placeholder.

## Rejection conditions

- Any of the three sections missing or empty.
- A placeholder such as `<!-- ... -->` left in place.
- A TTS session absent from the log.
- A tool named in the video but missing from the report declaration.
