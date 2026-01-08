# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**insight-agent-1** is a Python project (Python 3.13+) that appears to be an agent framework with LLM integration capabilities. The project uses `uv` for dependency management (a fast Python package installer) and includes configuration for multiple LLM providers.

## Setup and Development

### Prerequisites

- Python 3.13+ (specified in `.python-version`)
- `uv` package manager installed

### Initial Setup

```bash
# Install dependencies using uv
uv sync

# Activate the virtual environment (if needed)
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Unix/macOS
```

### Configuration

The project uses environment variables defined in `.env`. Key configuration areas:

- **LLM Configuration**: Currently configured for Volcano Engine Ark API (ARK_API_KEY, ARK_BASE_URL, ARK_MODEL)
- **GraphQL API**: GRAPHQL_ENDPOINT for backend communication
- **FastAPI Service**: API_HOST, API_PORT, and API_RELOAD settings
- **Agent Settings**: MAX_ITERATIONS and ENABLE_DEBUG_MODE

Note: The `.env` file is not committed to git. Ensure sensitive API keys are never committed.

### Running the Application

```bash
# Run the main application
python main.py

# Run with uv (recommended)
uv run main.py
```

## Project Structure

Currently the project has a minimal structure:

- `main.py`: Entry point with basic Hello World
- `pyproject.toml`: Project metadata and dependencies (currently empty)
- `.env`: Environment configuration with LLM and API settings
- `.python-version`: Python version specification (3.13)

**Note**: As the project grows, you may want to consider structuring it with:
- A `src/` or package directory for application code
- A `tests/` directory for unit tests
- Additional configuration modules for handling environment setup

## Development Notes

- The project is using `uv` for package management instead of traditional pip/venv. This provides faster dependency resolution and installation.
- The `.env` file contains API keys and should be added to `.gitignore` if not already handled (currently not explicitly listed but the project doesn't seem to track it).
- The project references multiple LLM providers (Volcano Engine Ark, Anthropic, Azure OpenAI) - functionality for switching between them may be planned.

## Dependencies

Currently no external dependencies are listed in `pyproject.toml`. As features are added, dependencies will need to be:

```bash
# Add dependencies using uv
uv add package_name

# Update the lock file
uv sync
```

## Git

The project is a git repository. Follow standard git practices:

```bash
# Check status before committing
git status

# Stage and commit changes
git add .
git commit -m "description"
```

Ensure `.env` files with API keys are never committed.
