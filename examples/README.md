# Tableau Lineage Extractor - Examples

This directory contains example scripts demonstrating how to use the Tableau Lineage Extractor.

## Examples

### 1. Basic Lineage Extraction (`basic_lineage_extraction.py`)

Demonstrates how to:
- Parse a Tableau Prep flow file
- Build column-level lineage
- Export lineage to JSON

Usage:
```bash
python basic_lineage_extraction.py
```

### 2. dbt Migration (`dbt_migration_example.py`)

Demonstrates how to:
- Translate a Tableau Prep flow to dbt
- Generate complete dbt project structure
- Create staging, intermediate, and mart models

Usage:
```bash
python dbt_migration_example.py
```

## Running Examples

1. Update the flow file path in each example to point to your `.tfl` file
2. Run the example:
   ```bash
   python examples/basic_lineage_extraction.py
   ```

## Using the CLI

For more functionality, use the CLI directly:

```bash
# Analyze a flow
tableau-lineage analyze your_flow.tfl --output analysis.json

# Extract lineage
tableau-lineage lineage your_flow.tfl --all-columns --output lineage.json

# Migrate to dbt
tableau-lineage dbt-migrate your_flow.tfl --output ./dbt_project --dialect snowflake
```

See `docs/CLI_USAGE.md` for complete CLI documentation.
