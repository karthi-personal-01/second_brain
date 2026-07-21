# AGENTS.md — Agent instructions for this repo

Purpose
- Help AI coding agents start quickly: where to run things, key files, and project conventions.

Quick start
- Create a virtual environment and install deps:

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows PowerShell
pip install -r requirements.txt
```

- Run the app (simple runner):

```bash
python app.py
```

- Run tests:

```bash
pytest -q
```

Key files (primary entry points)
- `app.py` — top-level runner and CLI entry.
- `build_graph.py` — graph-building logic.
- `capture.py` — capture processing utilities.
- `classify.py` — classification pipeline.
- `ask.py` — user-facing query helper.
- `data/` — runtime artifacts: [data/embeddings.json](data/embeddings.json) and [data/graph.json](data/graph.json).
- `raw/` — raw captures used as source test data.

Documentation links
- Architecture notes: [ARCHITECTURE.md](ARCHITECTURE.md)
- Implementation plan: [Implementation-plan.md](Implementation-plan.md)
- README: [README.md](README.md)

Conventions & environment
- Python project: prefer a venv and `pip install -r requirements.txt`.
- Tests use `pytest` in the `tests/` folder — see [tests/test_pipelines.py](tests/test_pipelines.py).
- Keep data artifacts in `data/` and raw captures in `raw/`.

Focus: "zgent autio"
- You asked to focus on `zgent autio`. If this refers to a feature or area, start by inspecting `raw/` captures and the ingestion path in `capture.py`, then `build_graph.py` and `classify.py` for downstream behavior. Link to relevant docs above rather than copying them.
- Do NOT modify live data files in `data/` without tests and backups.

When to update this file
- Add short, actionable instructions here if you add CI, new test commands, or split components (frontend/backend).

Next recommended customizations
- `AGENT-<feature>.md` skill for complex subsystems (e.g., ingestion, classification) with focused run/test commands.
- Lightweight prompts or skills for common tasks (run tests, reproduce bug, add feature branch checklist).

If you'd like, I can now:
- add a short skill for the ingestion pipeline, or
- create `.github/copilot-instructions.md` with a short agent role for PRs and tests.
