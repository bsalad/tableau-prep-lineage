# Tableau Lineage Extractor

A comprehensive tool for extracting column-level lineage from Tableau Prep flows, integrating with Tableau Server for end-to-end lineage tracking, and migrating flows to dbt code.

## Features

- **🔍 Local Flow Analysis**: Parse and analyze Tableau Prep flow files (`.tfl`)
- **📊 Column Lineage Tracking**: Build complete column-level dependency graphs
- **🌐 Server Integration**: Connect to Tableau Server for end-to-end lineage
- **📈 Impact Analysis**: Understand downstream dependencies and impacts
- **🔄 dbt Migration**: Automatically translate Tableau Prep flows to dbt code
- **📤 Multiple Export Formats**: JSON, CSV, GraphML, Neo4j
- **📊 Visualization**: Interactive lineage graphs and HTML reports

## Quick Start

### Installation

We recommend using `uv` for fast, reliable package management:

```bash
# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Setup using the automated script
chmod +x setup.sh
./setup.sh

# Activate virtual environment
source .venv/bin/activate

# Or use make
make install-dev
source .venv/bin/activate
```

See [QUICKSTART.md](QUICKSTART.md) for detailed setup instructions.

### Basic Usage

```bash
# Analyze a flow file
tableau-lineage analyze flow.tfl --output lineage.json

# Extract column lineage
tableau-lineage lineage flow.tfl --column employee_id

# Migrate to dbt
tableau-lineage dbt-migrate flow.tfl \
  --output ./my_dbt_project \
  --dialect snowflake

# Visualize lineage
tableau-lineage visualize lineage.json --interactive --open-browser
```

## Documentation

- **[Architecture](docs/ARCHITECTURE.md)** - System architecture and design
- **[Project Structure](docs/PROJECT_STRUCTURE.md)** - Directory layout and module organization
- **[dbt Migration Guide](docs/DBT_MIGRATION.md)** - How to migrate flows to dbt
- **[CLI Usage](docs/CLI_USAGE.md)** - Complete command reference
- **[Implementation Roadmap](docs/IMPLEMENTATION_ROADMAP.md)** - Development timeline

## Project Structure

```
tableau-lineage-extractor/
├── src/
│   ├── parser/          # Flow file parsing
│   ├── lineage/         # Lineage analysis
│   ├── models/          # Data models
│   ├── server/          # Tableau Server integration
│   ├── dbt/             # dbt migration
│   ├── exporters/       # Export formats
│   └── visualization/   # Visualization tools
├── tests/               # Test suite
├── docs/                # Documentation
└── examples/            # Usage examples
```

## Technology Stack

- **Python 3.11+**
- **Pydantic** - Data validation
- **NetworkX** - Graph analysis
- **tableauserverclient** - Tableau Server API
- **Jinja2** - dbt template generation
- **sqlglot** - SQL dialect translation
- **Plotly** - Interactive visualizations

## Supported Features

### Phase 1: Local Analysis ✅
- Parse all Tableau Prep node types
- Track column transformations
- Build dependency graphs
- Handle complex expressions

### Phase 2: Server Integration 🚧
- Authenticate with Tableau Server
- Download flows from server
- Track downstream dependencies
- Impact analysis

### Phase 3: Visualization ✅
- Interactive lineage graphs
- HTML reports
- Multiple export formats

### Phase 4: dbt Migration ✅
- Generate complete dbt projects
- Support multiple SQL dialects
- Auto-generate tests
- Preserve lineage metadata

## Supported Node Types

- **Input**: LoadSql, LoadExcel, LoadCsv
- **Transform**: AddColumn, RenameColumn, RemoveColumns, FilterOperation, Remap
- **Aggregate**: Aggregate, SuperAggregate
- **Join**: Join, LeftJoin, InnerJoin, OuterJoin
- **Union**: Union
- **Output**: OutputTde, OutputHyper, OutputCsv

## Supported SQL Dialects (dbt)

- Snowflake
- BigQuery
- PostgreSQL
- Redshift
- Databricks
- SQL Server

## Development

### Setup Development Environment

```bash
# Install development dependencies
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install

# Run tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint
ruff check src/ tests/

# Type check
mypy src/
```

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT License - see [LICENSE](LICENSE) for details.

## Roadmap

See [IMPLEMENTATION_ROADMAP.md](docs/IMPLEMENTATION_ROADMAP.md) for detailed development timeline.

### Current Status: Planning Phase
- ✅ Architecture designed
- ✅ Documentation created
- 🚧 Implementation starting Q1 2026

### Upcoming Milestones
- **Milestone 1** (Week 8): MVP with local flow parsing
- **Milestone 2** (Week 14): Server integration
- **Milestone 3** (Week 20): dbt migration
- **Milestone 4** (Week 24): Production release v1.0.0

## Support

- **Documentation**: [docs/](docs/)
- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions

## Authors

Your Team

## Acknowledgments

- Tableau community
- dbt community
- Open source contributors
