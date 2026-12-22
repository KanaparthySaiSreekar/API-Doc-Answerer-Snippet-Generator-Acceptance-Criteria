# API Docs Q&A

Upload API documentation, ask a question in plain English, and get an answer with citations and ready-to-use code snippets.

## How it works

1. OpenAPI files (YAML or JSON) and Markdown docs are split into sections.
2. The sections are stored in ChromaDB for semantic search.
3. A question retrieves the closest sections (5 by default).
4. An OpenAI model answers from those sections only, cites them, and writes the snippets.

Questions and answers are kept in SQLite, so past queries can be reopened from the history panel.

## Stack

FastAPI, ChromaDB, SQLAlchemy, OpenAI API, React, Vite.

## Run it

```bash
cd backend
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # add OPENAI_API_KEY
python main.py                  # http://localhost:8000
```

```bash
cd frontend
npm install
npm run dev                     # http://localhost:3000
```

`sample_docs/` has an invoice API spec and an authentication guide to try. [QUICKSTART.md](QUICKSTART.md) walks through a first query.

## Tests

```bash
cd backend && python -m pytest test_smoke.py -v
```

## Status

Prototype. Single user, no authentication. The model names are set in `backend/config.py` and can be overridden with `OPENAI_MODEL` and `OPENAI_EMBEDDING_MODEL`.

## License

MIT
