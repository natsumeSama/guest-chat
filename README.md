# Guest Chat

AI-powered guest communication and support automation for hospitality.

Guest Chat is designed to help property managers handle guest inquiries,
retrieve verified property information, manage operational requests and
escalate situations requiring human intervention.

## Project status

Under active development — Milestone 1: Project Foundation.

## Planned capabilities

- Multilingual guest communication
- Property-specific knowledge retrieval
- Hybrid retrieval with dense and sparse embeddings
- Human escalation and approval workflows
- Configurable assistant personalities
- Conversation memory and request tracking
- Automated evaluation and observability
- Progressive response automation
- Local and cloud model support

## Technology stack

| Component          | Technology         | Status      |
| ------------------ | ------------------ | ----------- |
| Language           | Python 3.13        | Implemented |
| Package management | uv                 | Implemented |
| API                | FastAPI            | Implemented |
| Configuration      | Pydantic Settings  | Implemented |
| Testing            | pytest             | Implemented |
| Code quality       | Ruff, mypy         | Implemented |
| CI                 | GitHub Actions     | Configured  |
| AI orchestration   | LangGraph          | Planned     |
| Database           | PostgreSQL         | Planned     |
| Vector database    | Qdrant             | Planned     |
| Retrieval          | Dense + BM25 + RRF | Planned     |
| Reranking          | Cross-encoder      | Planned     |

## Getting started

### Prerequisites

- Python 3.13
- uv
- Git

### Installation

Clone the repository and enter the project directory.

```bash
git clone <repository-url>
cd guest-chat
```

Install dependencies.

```bash
uv sync --locked
```

### Configuration

Create a local environment file from the provided template.

Windows:

```cmd
copy .env.example .env
```

Linux and macOS:

```bash
cp .env.example .env
```

Default configuration:

| Variable               | Default | Description                |
| ---------------------- | ------- | -------------------------- |
| GUEST_CHAT_PROFILE     | local   | Execution profile          |
| GUEST_CHAT_ALLOW_CLOUD | false   | Cloud access configuration |

Available profiles: `test`, `local`, `cloud`.

### Run the application

```bash
uv run uvicorn guest_chat.main:create_app --factory --reload
```

### API documentation

| Endpoint        | Description                       |
| --------------- | --------------------------------- |
| `/health`       | Application health check          |
| `/docs`         | Interactive Swagger documentation |
| `/redoc`        | ReDoc documentation               |
| `/openapi.json` | OpenAPI specification             |

## Development

### Formatting

```bash
uv run ruff format .
```

### Linting

```bash
uv run ruff check .
```

### Static type checking

```bash
uv run mypy
```

### Testing

```bash
uv run pytest -v
```

## Project structure

    guest-chat/
    ├── .github/workflows/    # Continuous integration
    ├── docs/                 # Technical documentation
    ├── src/guest_chat/       # Application source code
    │   ├── api/              # HTTP endpoints
    │   ├── config.py         # Application configuration
    │   └── main.py           # Application factory
    ├── tests/                # Automated tests
    ├── AGENTS.md             # AI development instructions
    ├── CLAUDE.md             # Claude Code integration
    ├── pyproject.toml        # Project configuration
    └── uv.lock               # Dependency lockfile

## Engineering principles

- Test-driven development
- Strict static typing
- Modular architecture
- Provider-independent AI components
- Explicit authorization and data isolation
- Evidence-grounded response generation
- Evaluation-driven model selection

## Documentation

- [Development roadmap](docs/ROADMAP.md)
- [Engineering instructions](AGENTS.md)
