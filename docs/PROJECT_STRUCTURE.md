# Project Structure

## Complete Directory Layout

```
tableau-lineage-extractor/
├── src/
│   ├── __init__.py
│   │
│   ├── parser/                      # Flow file parsing
│   │   ├── __init__.py
│   │   ├── flow_parser.py           # Main flow JSON parser
│   │   ├── node_parser.py           # Individual node extraction
│   │   ├── transformation_parser.py # Transformation logic parser
│   │   ├── expression_parser.py     # Calculate field expression parser
│   │   └── connection_parser.py     # Data source connection parser
│   │
│   ├── lineage/                     # Lineage analysis
│   │   ├── __init__.py
│   │   ├── column_tracker.py        # Track column transformations
│   │   ├── dependency_graph.py      # Build DAG of dependencies
│   │   ├── lineage_builder.py       # Construct complete lineage
│   │   └── impact_analyzer.py       # Impact analysis
│   │
│   ├── models/                      # Data models
│   │   ├── __init__.py
│   │   ├── flow_model.py            # Flow metadata model
│   │   ├── node_model.py            # Node types and definitions
│   │   ├── column_model.py          # Column metadata and lineage
│   │   └── transformation_model.py  # Transformation operations
│   │
│   ├── server/                      # Tableau Server integration
│   │   ├── __init__.py
│   │   ├── tableau_client.py        # REST API client
│   │   ├── flow_discovery.py        # Discover flows on server
│   │   ├── workbook_analyzer.py     # Analyze workbooks
│   │   └── data_source_tracker.py   # Track published data sources
│   │
│   ├── integration/                 # End-to-end integration
│   │   ├── __init__.py
│   │   ├── full_lineage_builder.py  # Combine local + server lineage
│   │   ├── cross_reference.py       # Link outputs to data sources
│   │   └── metadata_enricher.py     # Add server metadata
│   │
│   ├── exporters/                   # Export formats
│   │   ├── __init__.py
│   │   ├── json_exporter.py         # JSON export
│   │   ├── csv_exporter.py          # CSV/tabular export
│   │   ├── graphml_exporter.py      # GraphML for viz tools
│   │   └── neo4j_exporter.py        # Neo4j graph database (optional)
│   │
│   ├── visualization/               # Visualization tools
│   │   ├── __init__.py
│   │   ├── graph_renderer.py        # Interactive graphs
│   │   ├── report_generator.py      # HTML/PDF reports
│   │   └── dashboard.py             # Web interface (optional)
│   │
│   ├── dbt/                         # dbt migration module
│   │   ├── __init__.py
│   │   ├── dbt_translator.py        # Main orchestrator
│   │   ├── model_generator.py       # Generate dbt SQL models
│   │   ├── source_generator.py      # Create source YAML
│   │   ├── test_generator.py        # Generate dbt tests
│   │   ├── macro_generator.py       # Create dbt macros
│   │   ├── project_scaffolder.py    # dbt project setup
│   │   │
│   │   ├── mappers/                 # Transformation mappers
│   │   │   ├── __init__.py
│   │   │   ├── transform_mapper.py  # Map transformations to SQL
│   │   │   ├── aggregate_mapper.py  # Convert aggregations
│   │   │   ├── join_mapper.py       # Translate joins
│   │   │   ├── filter_mapper.py     # Convert filters
│   │   │   └── expression_translator.py  # Tableau calc to SQL
│   │   │
│   │   └── templates/               # Jinja2 templates
│   │       ├── dbt_project.yml.j2
│   │       ├── staging_model.sql.j2
│   │       ├── intermediate_model.sql.j2
│   │       ├── mart_model.sql.j2
│   │       ├── source.yml.j2
│   │       └── schema.yml.j2
│   │
│   ├── cli.py                       # Command-line interface
│   └── api.py                       # REST API (optional)
│
├── tests/                           # Test suite
│   ├── __init__.py
│   ├── conftest.py                  # Pytest configuration
│   │
│   ├── unit/                        # Unit tests
│   │   ├── __init__.py
│   │   ├── test_flow_parser.py
│   │   ├── test_node_parser.py
│   │   ├── test_column_tracker.py
│   │   ├── test_lineage_builder.py
│   │   ├── test_dbt_translation.py
│   │   └── test_expression_translator.py
│   │
│   ├── integration/                 # Integration tests
│   │   ├── __init__.py
│   │   ├── test_end_to_end.py
│   │   ├── test_server_integration.py
│   │   └── test_dbt_e2e.py
│   │
│   └── fixtures/                    # Test data
│       ├── sample_flows/
│       │   ├── simple_flow.tfl
│       │   ├── complex_flow.tfl
│       │   └── hr_flow.tfl
│       └── expected_dbt_output/
│           ├── staging/
│           ├── intermediate/
│           └── marts/
│
├── docs/                            # Documentation
│   ├── ARCHITECTURE.md
│   ├── PROJECT_STRUCTURE.md
│   ├── DBT_MIGRATION.md
│   ├── CLI_USAGE.md
│   ├── API_REFERENCE.md
│   ├── IMPLEMENTATION_ROADMAP.md
│   └── CONTRIBUTING.md
│
├── examples/                        # Usage examples
│   ├── basic_lineage_extraction/
│   │   ├── README.md
│   │   └── example.py
│   ├── server_integration/
│   │   ├── README.md
│   │   └── example.py
│   └── dbt_migration/
│       ├── README.md
│       ├── sample_flow.tfl
│       └── expected_output/
│
├── .github/                         # GitHub configuration
│   └── workflows/
│       ├── ci.yml                   # Continuous integration
│       ├── release.yml              # Release automation
│       └── docs.yml                 # Documentation deployment
│
├── .gitignore
├── .pre-commit-config.yaml
├── pyproject.toml                   # Project configuration
├── setup.py                         # Package setup
├── requirements.txt                 # Dependencies
├── requirements-dev.txt             # Development dependencies
├── README.md
├── CHANGELOG.md
├── LICENSE
└── .env.example                     # Example environment variables
```

## Generated dbt Project Structure

When migrating a Tableau Prep flow to dbt, the tool generates:

```
generated_dbt_project/
├── dbt_project.yml                  # dbt project configuration
├── profiles.yml.template            # Connection profiles template
├── packages.yml                     # dbt package dependencies
│
├── models/
│   ├── staging/                     # Staging layer (source inputs)
│   │   ├── _staging.yml             # Staging model documentation
│   │   ├── stg_hr_timesheet_sheet_sheet.sql
│   │   ├── stg_hr_employee.sql
│   │   └── stg_<source_table>.sql
│   │
│   ├── intermediate/                # Intermediate transformations
│   │   ├── _intermediate.yml
│   │   ├── int_employee_with_entity.sql
│   │   ├── int_target_hours_aggregated.sql
│   │   └── int_<transformation>.sql
│   │
│   └── marts/                       # Business-ready marts
│       ├── hr/                      # Subject area
│       │   ├── _hr.yml
│       │   ├── fct_hr_contract_statistics.sql
│       │   └── dim_employee.sql
│       └── _marts.yml
│
├── macros/                          # Custom macros
│   ├── tableau_prep_functions.sql   # Tableau function equivalents
│   └── custom_aggregations.sql
│
├── tests/                           # Custom tests
│   └── generic/
│       └── test_data_quality.sql
│
├── seeds/                           # Reference data
│   └── reference_data.csv
│
├── snapshots/                       # Snapshots (if needed)
│   └── <snapshot_name>.sql
│
└── analyses/                        # Ad-hoc analyses
    └── flow_lineage_documentation.sql
```

## Configuration Files

### pyproject.toml
```toml
[project]
name = "tableau-lineage-extractor"
version = "1.0.0"
description = "Extract column lineage from Tableau Prep flows and migrate to dbt"
authors = [{name = "Your Team", email = "team@example.com"}]
readme = "README.md"
requires-python = ">=3.11"
license = {text = "MIT"}

dependencies = [
    "pydantic>=2.0",
    "networkx>=3.0",
    "sqlalchemy>=2.0",
    "tableauserverclient>=0.28",
    "jinja2>=3.1",
    "sqlparse>=0.4",
    "sqlglot>=20.0",
    "click>=8.1",
    "rich>=13.0",
    "pyyaml>=6.0",
    "structlog>=23.0",
    "python-dotenv>=1.0",
]

[project.optional-dependencies]
dbt = [
    "dbt-core>=1.7",
    "dbt-snowflake>=1.7",
    "dbt-bigquery>=1.7",
    "dbt-postgres>=1.7",
]
validation = [
    "great-expectations>=0.18",
    "pandas>=2.0",
]
viz = [
    "plotly>=5.0",
    "dash>=2.14",
]
dev = [
    "pytest>=7.4",
    "pytest-cov>=4.1",
    "pytest-mock>=3.11",
    "black>=23.0",
    "ruff>=0.1",
    "mypy>=1.5",
    "pre-commit>=3.4",
]
all = [
    "tableau-lineage-extractor[dbt,validation,viz,dev]",
]

[project.scripts]
tableau-lineage = "tableau_lineage.cli:main"

[tool.black]
line-length = 100
target-version = ['py311']

[tool.ruff]
select = ["E", "F", "I", "N", "W", "UP"]
line-length = 100
target-version = "py311"

[tool.mypy]
python_version = "3.11"
strict = true
warn_return_any = true
warn_unused_configs = true

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
addopts = "--cov=src --cov-report=html --cov-report=term-missing"

[build-system]
requires = ["setuptools>=68.0"]
build-backend = "setuptools.build_meta"
```

### .pre-commit-config.yaml
```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-json
      - id: check-added-large-files

  - repo: https://github.com/psf/black
    rev: 23.10.0
    hooks:
      - id: black

  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.1.3
    hooks:
      - id: ruff
        args: [--fix]

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.6.0
    hooks:
      - id: mypy
        additional_dependencies: [types-all]
```

## Module Responsibilities

### Parser Module
**Purpose**: Parse Tableau Prep flow JSON files and extract structured data  
**Input**: `.tfl` files (Tableau flow files)  
**Output**: Structured Python objects representing flows, nodes, and transformations

### Lineage Module
**Purpose**: Build column-level lineage graphs  
**Input**: Parsed flow objects  
**Output**: Dependency graphs showing column transformations and lineage

### Models Module
**Purpose**: Define data structures and schemas  
**Input**: N/A  
**Output**: Pydantic models for type safety and validation

### Server Module
**Purpose**: Interact with Tableau Server REST API  
**Input**: Server credentials, flow/workbook identifiers  
**Output**: Server metadata, downstream dependencies

### Integration Module
**Purpose**: Combine local and server lineage data  
**Input**: Local lineage + server metadata  
**Output**: Complete end-to-end lineage

### Exporters Module
**Purpose**: Export lineage in various formats  
**Input**: Lineage graphs  
**Output**: JSON, CSV, GraphML, Neo4j exports

### Visualization Module
**Purpose**: Generate visual representations of lineage  
**Input**: Lineage graphs  
**Output**: Interactive graphs, HTML reports, dashboards

### dbt Module
**Purpose**: Translate Tableau Prep flows to dbt code  
**Input**: Parsed flow objects  
**Output**: Complete dbt project with models, tests, and documentation
