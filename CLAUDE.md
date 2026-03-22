# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Status

This is a new FastAPI project. `main.py` is the entry point but currently empty.

## My Preferences
- This is a learning project. Explain what each new concept does.
- Use Python type hints everywhere.
- Keep code simple - no abstractions I haven't seen yet.
- Default to SQLite fo database unless I specify otherwise.

## Commands

Once dependencies are installed, typical commands for a FastAPI project:

```bash
# Install dependencies
pip install -r requirements.txt

# Run dev server with auto-reload
uvicorn main:app --reload

# Run tests
pytest

# Lint
ruff check .

# Format
ruff format .
```


