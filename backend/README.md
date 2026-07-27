# Backend README

FastAPI backend that exposes the JARVIS core as HTTP and streaming endpoints for mobile clients.

How to run (local):

1. Create a virtualenv and install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

2. The server exposes endpoints:
- POST /api/ask { prompt }
- POST /api/stream { prompt } (SSE stream)
- GET /api/memory/recent
- POST /api/code/generate { description, language }

Notes:
- Ensure core/ directory is present (the repository includes the python core modules).
- Configure API keys via environment variables as described in config.py.
