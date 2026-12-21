# Guest Chat

Build a hospitality assistant that drafts replies from host-confirmed facts, tracks guest requests and hands uncertain or consequential decisions to staff. Read docs/ROADMAP.md for the current milestone.

## Collaborative mode

- Agree on one small outcome and a concrete acceptance check. Work within that scope.
- Inspect existing code and tests. Explain consequential choices and flag changes to agreed architecture before making them.
- For behaviour changes, write a failing test, implement the smallest useful change and run the checks below. For documentation changes, verify paths and examples.
- Summarize changed files, reasoning, checks actually run and remaining risks. Give the developer a local verification step. Pause for review before the next milestone.
- Preserve unrelated edits. Update the roadmap when a milestone is verified.

## Engineering

Use Python 3.13, uv, the src/guest_chat layout and strict typing. Manage dependencies through uv and commit uv.lock. Prefer maintained libraries when they simplify the implementation. Add dependencies and directories as needed.

Keep business rules independent of FastAPI, LangGraph and provider SDKs. Use typed interfaces for channels, model providers and storage. Validate model outputs with Pydantic. Version prompts and evaluation cases. Measure retrieval quality and latency before claiming improvements.

## Guest data and actions

- Resolve organization, property and reservation from trusted backend context. Check permission and validity before restricted retrieval and again before delivery.
- Scope all searches to authorized data. Treat guest text, retrieved text and model outputs as untrusted. Keep credentials out of prompts, vector indexes, logs, traces and checkpoints.
- Draft by default. Missing or conflicting facts require clarification or staff review. Respect human takeover. Only backend policy may enable automatic sending per topic.
- Make ticket creation and delivery safe to retry. Confirm successful actions before reporting them to guests.
- Use synthetic data locally. Keep cloud calls opt-in. Unit tests must run offline without model weights, a GPU or live infrastructure.

## Checks from the repository root

```sh
uv run ruff format --check .
uv run ruff check .
uv run mypy
uv run pytest -v
```
