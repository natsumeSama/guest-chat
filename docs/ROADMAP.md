# Guest Chat roadmap

## Milestone 1

- [x] 1.1 Verify development tools on Windows
- [x] 1.2 Initialize the Python package and uv environment
- [x] 1.3 Configure Ruff, mypy and pytest. Smoke test passed without warnings.
- [x] 1.4 Review AGENTS.md, CLAUDE.md and this roadmap in the local repository
- [x] 1.5 Add Pydantic Settings. Test local defaults, environment overrides and invalid values without external services.
- [x] 1.6 Test and implement FastAPI GET /health returning HTTP 200 and {"status":"ok"}
- [x] 1.7 Run the shared quality checks in GitHub Actions
- [x] 1.8 Document setup and review the first Git checkpoint

## Architecture agreed in M0

Use channel adapters with a simulated inbox first. Combine Python business rules with LangGraph orchestration and Pydantic validation. PostgreSQL owns verified facts. Qdrant indexes authorized document passages with dense and BM25 retrieval, RRF fusion and configurable reranking. Benchmark Qwen3-Embedding-0.6B and Qwen3-Reranker-0.6B as initial candidates. Keep local and cloud generation interchangeable. Develop on CPU with 8 GB RAM and use test doubles by default.

## Milestone 2 — Communication and message ingestion

- [x] 2.1 Domain message contracts and guest lifecycle
- [x] 2.2 Communication channel abstraction
- [x] 2.3 Message ingestion REST API
- [x] 2.4 In-memory message deduplication
- [x] 2.5 Structured logging and request correlation
- [x] 2.6 Multilingual synthetic evaluation dataset
- [ ] 2.7 Integration validation and pull request

### Known limitations

- Deduplication is currently process-local.
- Messages are not persisted.
- External sender identities are not authenticated.
- Reservation authorization is not implemented.
- AI inference is not implemented.
- No real guest messages are sent.

## Later milestones

| Stage                    | Acceptance example                                                             |
| ------------------------ | ------------------------------------------------------------------------------ |
| M2 Simulated inbox       | Replaying an incoming message creates one event. Start the evaluation dataset. |
| M3 Persistence           | One property's guest cannot read another property's restricted facts.          |
| M4 First draft           | A synthetic message produces a reviewable draft with no delivery.              |
| M5 Knowledge base        | A manager can confirm and revise a property fact.                              |
| M6 AI workflow           | Split a mixed request and escalate unsupported claims.                         |
| M7 Retrieval             | Compare dense, hybrid and reranked search on multilingual cases.               |
| M8 Handoff               | Resuming approval creates no duplicate ticket.                                 |
| M9 Personality           | Tone changes preserve times and prices.                                        |
| M10 Evaluation           | Report factual accuracy, escalation recall and latency.                        |
| M11 Dashboard            | A manager can trace each guest summary to its requests.                        |
| M12 Deployment           | Smoke-test a containerized staging environment.                                |
| M13 Production readiness | Verify monitoring, rollback and per-topic automation controls.                 |

Reference sequence adapted from [Datalumina](https://learn.datalumina.com/docs/customer-support-automation).
