# AI Workflow Automation

Natural language → executable workflow automation.

## Quick Start

```bash
# Install
pip install -e .

# Run API server
uvicorn src.main:app --reload

# Use CLI
python -m src.cli "Every time a new lead signs up in Typeform, add to Google Sheets"
```

## Environment

```
OPENAI_API_KEY=sk-...
DATABASE_URL=sqlite:///workflows.db
```

## Architecture

```
src/
├── main.py          # FastAPI app
├── parser.py        # NL → workflow JSON
├── executor.py      # Run workflows
├── integrations/    # Connectors (HTTP, Slack, etc.)
└── storage.py       # SQLite persistence
```

## Status

- [x] 1-pager created
- [ ] Core NL parser
- [ ] Basic integrations (HTTP, Webhook, Slack)
- [ ] Execution engine
- [ ] SQLite storage

---

*Generated: 2026-03-20*
