# Quick Start with uv

## Prerequisites

Install `uv` (fast Python package manager):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Setup

### Option 1: Using the setup script (Recommended)
```bash
chmod +x setup.sh
./setup.sh
source .venv/bin/activate
```

### Option 2: Using Makefile
```bash
make install-dev
source .venv/bin/activate
```

### Option 3: Manual setup with uv
```bash
# Create virtual environment
uv venv

# Activate virtual environment
source .venv/bin/activate  # On macOS/Linux
# or
.venv\Scripts\activate     # On Windows

# Install package with dev dependencies
uv pip install -e ".[dev]"
```

## Verify Installation

```bash
# Check CLI is installed
tableau-lineage --version

# Show help
tableau-lineage --help
```

## Quick Test

```bash
# Analyze your flow
tableau-lineage analyze "220406_Flow_HR_Contract_HR_Statistics_DEV copy/flow" --output analysis.json

# Extract lineage
tableau-lineage lineage "220406_Flow_HR_Contract_HR_Statistics_DEV copy/flow" --all-columns --output lineage.json

# Migrate to dbt
tableau-lineage dbt-migrate "220406_Flow_HR_Contract_HR_Statistics_DEV copy/flow" --output ./dbt_project --dialect snowflake
```

## Development Workflow

```bash
# Format code
make format

# Run lints
make lint

# Run tests
make test

# Type check
make typecheck
```

## Why uv?

- **Fast**: 10-100x faster than pip
- **Reliable**: Deterministic dependency resolution
- **Modern**: Built in Rust, actively maintained
- **Compatible**: Drop-in replacement for pip/pip-tools

## Virtual Environment Location

The virtual environment is created in `.venv/` directory (gitignored).

To deactivate:
```bash
deactivate
```

To reactivate:
```bash
source .venv/bin/activate
```
