# Tableau Prep Flow Lineage Extraction Tool - Architecture

## Overview

This tool extracts column-level lineage from Tableau Prep flow files and provides capabilities to:
1. Parse and analyze Tableau Prep flow JSON files locally
2. Integrate with Tableau Server API for end-to-end lineage tracking
3. Migrate Tableau Prep flows to dbt code

## Architecture Phases

### Phase 1: Local Flow File Analysis

Extract and analyze lineage from Tableau Prep flow files stored locally.

#### 1.1 Core Components

**Parser Module** (`src/parser/`)
- `flow_parser.py`: Parse Tableau Prep flow JSON files
- `node_parser.py`: Extract individual node metadata
- `transformation_parser.py`: Parse transformation logic (aggregations, calculations, filters)
- `connection_parser.py`: Extract data source connections

**Lineage Engine** (`src/lineage/`)
- `column_tracker.py`: Track column transformations through the flow
- `dependency_graph.py`: Build directed acyclic graph (DAG) of column dependencies
- `lineage_builder.py`: Construct complete column-level lineage
- `expression_parser.py`: Parse calculated field expressions

**Models** (`src/models/`)
- `flow_model.py`: Flow metadata model
- `node_model.py`: Node types (Input, Transform, Aggregate, Join, Union, Output)
- `column_model.py`: Column metadata and lineage
- `transformation_model.py`: Transformation operations

#### 1.2 Supported Node Types

- **Input Nodes**: `LoadSql`, `LoadExcel`, `LoadCsv`
- **Transform Nodes**: `AddColumn`, `RenameColumn`, `RemoveColumns`, `FilterOperation`, `Remap`
- **Aggregate Nodes**: `Aggregate`, `SuperAggregate`
- **Join Nodes**: `Join`, `LeftJoin`, `InnerJoin`, `OuterJoin`
- **Union Nodes**: `Union`
- **Output Nodes**: `OutputTde`, `OutputHyper`, `OutputCsv`

### Phase 2: Tableau Server API Integration

Extend lineage tracking to include downstream dependencies via Tableau Server.

#### 2.1 Server Integration Module (`src/server/`)

- `tableau_client.py`: Tableau Server REST API client
- `flow_discovery.py`: Discover flows on server
- `workbook_analyzer.py`: Analyze workbooks consuming flow outputs
- `data_source_tracker.py`: Track published data sources
- `impact_analyzer.py`: Downstream impact analysis

#### 2.2 End-to-End Lineage (`src/integration/`)

- `full_lineage_builder.py`: Combine local + server lineage
- `cross_reference.py`: Link flow outputs to workbook data sources
- `metadata_enricher.py`: Add server metadata (owner, schedule, certifications)

### Phase 3: Output & Visualization

Generate various output formats and visualizations of lineage.

#### 3.1 Export Formats (`src/exporters/`)

- `json_exporter.py`: JSON lineage export
- `graphml_exporter.py`: GraphML for visualization tools
- `csv_exporter.py`: Tabular lineage reports
- `neo4j_exporter.py`: Neo4j graph database export (optional)

#### 3.2 Visualization (`src/visualization/`)

- `graph_renderer.py`: Interactive lineage graphs (using NetworkX + Plotly)
- `report_generator.py`: HTML/PDF reports
- `dashboard.py`: Flask/FastAPI web interface (optional)

### Phase 4: dbt Code Generation

Translate Tableau Prep flows into dbt models for modernization.

#### 4.1 dbt Generator Module (`src/dbt/`)

**Core Components:**
- `dbt_translator.py`: Main orchestrator for flow → dbt conversion
- `model_generator.py`: Generate dbt SQL models from nodes
- `source_generator.py`: Create dbt source YAML definitions
- `test_generator.py`: Generate dbt tests from flow validations
- `macro_generator.py`: Create reusable dbt macros
- `project_scaffolder.py`: Set up complete dbt project structure

**Transformation Mappers:**
- `transform_mapper.py`: Map Tableau transformations to SQL
- `aggregate_mapper.py`: Convert aggregations to dbt models
- `join_mapper.py`: Translate joins to SQL/refs
- `expression_translator.py`: Convert Tableau calc expressions to SQL
- `filter_mapper.py`: Convert filters to WHERE/HAVING clauses

#### 4.2 Node Type to dbt Model Mapping

```
Tableau Prep Node          →  dbt Artifact
──────────────────────────────────────────────
LoadSql/Input              →  source in sources.yml
SuperTransform/Clean       →  staging model (stg_)
SuperAggregate/Aggregate   →  intermediate model (int_)
Join                       →  intermediate model with CTEs
Union                      →  intermediate model with UNION ALL
Output                     →  mart model (mart_/fct_/dim_)
Calculations               →  SQL expressions or macros
Filters                    →  WHERE clauses or dbt tests
```

## Technology Stack

### Core Dependencies
- Python 3.11+
- Pydantic (data validation)
- NetworkX (graph analysis)
- SQLAlchemy (metadata storage)

### Server Integration
- tableauserverclient (official SDK)
- requests + JWT authentication

### dbt Migration
- Jinja2 (templating)
- sqlparse (SQL formatting)
- sqlglot (SQL dialect translation)
- dbt-core (for validation)

### Visualization
- Plotly/Cytoscape.js
- FastAPI (web API)

### Testing
- pytest + pytest-cov
- unittest.mock
- hypothesis (property-based testing)

### CI/CD
- GitHub Actions
- pre-commit hooks
- black, ruff, mypy

## Development Best Practices

### 1. Code Quality
```toml
# pyproject.toml
[tool.black]
line-length = 100
target-version = ['py311']

[tool.ruff]
select = ["E", "F", "I", "N", "W", "UP"]
line-length = 100

[tool.mypy]
python_version = "3.11"
strict = true
warn_return_any = true
warn_unused_configs = true
```

### 2. Configuration Management
- Use `.env` files for credentials (never commit)
- Pydantic Settings for type-safe config
- Separate configs: `dev`, `staging`, `prod`

### 3. Error Handling
- Custom exception hierarchy
- Comprehensive logging (structlog)
- Graceful degradation for unknown node types

### 4. Testing Strategy
- Unit tests: 80%+ coverage
- Integration tests with sample flows
- Mock Tableau Server API responses
- Property-based testing for transformations

### 5. Documentation
- Docstrings (Google style)
- Type hints everywhere
- API documentation (Sphinx)
- User guide with examples

### 6. Performance
- Lazy loading for large flows
- Caching for server API calls
- Parallel processing for multiple flows
- Progress bars (tqdm)

### 7. Security
- Never log credentials
- Secure credential storage (keyring)
- Input validation (Pydantic)
- Rate limiting for API calls

## SQL Dialect Support

The dbt migration module supports:
- Snowflake
- BigQuery
- Redshift
- PostgreSQL
- Databricks
- SQL Server

## Key Features

### Phase 1 (Local Analysis)
1. ✓ Parse all node types from flow JSON
2. ✓ Track column renames, calculations, aggregations
3. ✓ Build column-level dependency graph
4. ✓ Handle complex expressions (IF/CASE statements)
5. ✓ Support for joins (left, right, inner, full outer)
6. ✓ Union operations
7. ✓ Filter impact analysis

### Phase 2 (Server Integration)
1. ✓ Authenticate with Tableau Server
2. ✓ Discover flows by project/owner
3. ✓ Download flow definitions
4. ✓ Find workbooks using flow outputs
5. ✓ Track published data sources
6. ✓ Extract workbook field usage
7. ✓ Build end-to-end lineage map

### Phase 3 (Advanced)
1. ✓ Change impact analysis
2. ✓ Data quality monitoring integration
3. ✓ Automated documentation generation
4. ✓ Slack/email notifications for lineage changes
5. ✓ Version comparison
6. ✓ Compliance reporting

### Phase 4 (dbt Migration)
1. ✓ Generate complete dbt project structure
2. ✓ Translate all node types to dbt models
3. ✓ Auto-generate dbt tests
4. ✓ Create reusable macros
5. ✓ Preserve lineage metadata
6. ✓ Support multiple SQL dialects
7. ✓ Validation and comparison tools
