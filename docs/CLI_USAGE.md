# CLI Usage Guide

## Installation

```bash
# Install from source
git clone <repository-url>
cd tableau-lineage-extractor
pip install -e .

# Install with all optional dependencies
pip install -e ".[all]"

# Install specific features
pip install -e ".[dbt]"        # dbt migration only
pip install -e ".[viz]"        # visualization only
pip install -e ".[validation]" # validation tools only
```

## Configuration

### Environment Variables

Create a `.env` file in your project root:

```bash
# Tableau Server Configuration
TABLEAU_SERVER_URL=https://tableau.company.com
TABLEAU_USERNAME=your_username
TABLEAU_PASSWORD=your_password
TABLEAU_SITE_ID=your_site

# Or use token authentication
TABLEAU_TOKEN_NAME=your_token_name
TABLEAU_TOKEN_VALUE=your_token_value

# Database Configuration (for dbt migration)
DB_HOST=your_db_host
DB_PORT=5432
DB_NAME=your_database
DB_USER=your_user
DB_PASSWORD=your_password

# Optional: Neo4j for graph storage
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password
```

### Configuration File

Create `config.yaml`:

```yaml
# Lineage extraction settings
lineage:
  max_depth: 10
  include_system_fields: false
  track_filters: true

# dbt migration settings
dbt:
  default_dialect: snowflake
  naming_convention: analytics_engineering
  generate_tests: true
  generate_docs: true
  model_materialization:
    staging: view
    intermediate: view
    marts: table

# Server settings
server:
  request_timeout: 30
  max_retries: 3
  verify_ssl: true

# Output settings
output:
  default_format: json
  pretty_print: true
  include_metadata: true
```

## Command Reference

### General Commands

```bash
# Show version
tableau-lineage --version

# Show help
tableau-lineage --help

# Verbose output
tableau-lineage --verbose <command>

# Debug mode
tableau-lineage --debug <command>
```

### Phase 1: Local Flow Analysis

#### Analyze Flow File

```bash
# Basic analysis
tableau-lineage analyze flow.tfl

# Specify output file
tableau-lineage analyze flow.tfl --output lineage.json

# Different output formats
tableau-lineage analyze flow.tfl --format json
tableau-lineage analyze flow.tfl --format csv
tableau-lineage analyze flow.tfl --format graphml

# Include visualizations
tableau-lineage analyze flow.tfl --output lineage.json --visualize

# Filter by specific nodes
tableau-lineage analyze flow.tfl --nodes "node-id-1,node-id-2"

# Analyze multiple flows
tableau-lineage analyze ./flows/*.tfl --output batch_results/
```

#### Extract Column Lineage

```bash
# Get lineage for specific column
tableau-lineage lineage flow.tfl --column wca_target_hours_by_year

# Get lineage for all columns
tableau-lineage lineage flow.tfl --all-columns

# Output as graph
tableau-lineage lineage flow.tfl --column employee_id --graph

# Trace back to sources
tableau-lineage lineage flow.tfl --column output_field --trace-to-source

# JSON output
tableau-lineage lineage flow.tfl --column employee_id --output lineage.json
```

#### Validate Flow

```bash
# Check for errors in flow definition
tableau-lineage validate flow.tfl

# Check for broken references
tableau-lineage validate flow.tfl --check-references

# Validate against schema
tableau-lineage validate flow.tfl --schema-check

# Performance analysis
tableau-lineage validate flow.tfl --performance-check
```

### Phase 2: Server Integration

#### Connect to Tableau Server

```bash
# List all flows
tableau-lineage server list-flows \
  --url https://tableau.company.com \
  --token-name <token> \
  --token-value <value>

# List flows in specific project
tableau-lineage server list-flows \
  --url https://tableau.company.com \
  --project "HR Analytics" \
  --token-name <token> \
  --token-value <value>

# Download flow from server
tableau-lineage server download \
  --url https://tableau.company.com \
  --flow-id <flow-id> \
  --output flow.tfl \
  --token-name <token> \
  --token-value <value>
```

#### Full Lineage Extraction

```bash
# Extract end-to-end lineage from server
tableau-lineage server full-lineage \
  --url https://tableau.company.com \
  --project "HR Analytics" \
  --flow "HR_Contract_Statistics" \
  --output full_lineage.json \
  --token-name <token> \
  --token-value <value>

# Include downstream workbooks
tableau-lineage server full-lineage \
  --url https://tableau.company.com \
  --flow "HR_Contract_Statistics" \
  --include-workbooks \
  --output full_lineage.json

# Include field-level usage in workbooks
tableau-lineage server full-lineage \
  --url https://tableau.company.com \
  --flow "HR_Contract_Statistics" \
  --include-workbooks \
  --field-level-usage \
  --output full_lineage.json
```

#### Impact Analysis

```bash
# Find what depends on a flow
tableau-lineage server impact \
  --url https://tableau.company.com \
  --flow "HR_Contract_Statistics" \
  --token-name <token> \
  --token-value <value>

# Find what depends on specific output
tableau-lineage server impact \
  --url https://tableau.company.com \
  --datasource "HR_Statistics_Output" \
  --token-name <token> \
  --token-value <value>

# Find workbooks using specific column
tableau-lineage server impact \
  --url https://tableau.company.com \
  --datasource "HR_Statistics_Output" \
  --column employee_id \
  --token-name <token> \
  --token-value <value>
```

### Phase 3: Visualization & Export

#### Visualize Lineage

```bash
# Generate interactive graph
tableau-lineage visualize lineage.json --interactive

# Open in browser automatically
tableau-lineage visualize lineage.json --open-browser

# Save as static image
tableau-lineage visualize lineage.json --output graph.png

# Generate HTML report
tableau-lineage visualize lineage.json --html --output report.html

# Customize graph layout
tableau-lineage visualize lineage.json \
  --layout hierarchical \
  --interactive \
  --open-browser
```

#### Export Lineage

```bash
# Export to Neo4j
tableau-lineage export lineage.json \
  --format neo4j \
  --neo4j-uri bolt://localhost:7687 \
  --neo4j-user neo4j \
  --neo4j-password password

# Export to CSV (tabular)
tableau-lineage export lineage.json \
  --format csv \
  --output lineage_table.csv

# Export to GraphML
tableau-lineage export lineage.json \
  --format graphml \
  --output lineage.graphml

# Export documentation
tableau-lineage export lineage.json \
  --format markdown \
  --output LINEAGE_DOCS.md
```

### Phase 4: dbt Migration

#### Migrate Single Flow

```bash
# Basic migration
tableau-lineage dbt-migrate flow.tfl \
  --output ./my_dbt_project \
  --dialect snowflake

# Advanced migration with all features
tableau-lineage dbt-migrate flow.tfl \
  --output ./my_dbt_project \
  --dialect snowflake \
  --naming-convention analytics_engineering \
  --generate-tests \
  --generate-docs \
  --include-macros

# Dry run (preview without creating files)
tableau-lineage dbt-migrate flow.tfl \
  --output ./my_dbt_project \
  --dialect bigquery \
  --dry-run

# Different SQL dialects
tableau-lineage dbt-migrate flow.tfl --dialect snowflake
tableau-lineage dbt-migrate flow.tfl --dialect bigquery
tableau-lineage dbt-migrate flow.tfl --dialect postgres
tableau-lineage dbt-migrate flow.tfl --dialect redshift
tableau-lineage dbt-migrate flow.tfl --dialect databricks
```

#### Batch Migration

```bash
# Migrate all flows in directory
tableau-lineage dbt-migrate-batch \
  --flows-dir ./tableau_flows \
  --output ./dbt_project \
  --dialect snowflake

# Organize by subject area
tableau-lineage dbt-migrate-batch \
  --flows-dir ./tableau_flows \
  --output ./dbt_project \
  --dialect snowflake \
  --organize-by-subject

# Merge into existing dbt project
tableau-lineage dbt-migrate-batch \
  --flows-dir ./tableau_flows \
  --output ./existing_dbt_project \
  --merge \
  --dialect snowflake
```

#### Migrate from Server

```bash
# Migrate flows from Tableau Server
tableau-lineage dbt-migrate-server \
  --url https://tableau.company.com \
  --project "HR Analytics" \
  --output ./dbt_project \
  --dialect snowflake \
  --token-name <token> \
  --token-value <value>

# Migrate specific flow from server
tableau-lineage dbt-migrate-server \
  --url https://tableau.company.com \
  --flow "HR_Contract_Statistics" \
  --output ./dbt_project \
  --dialect snowflake
```

#### Validate Migration

```bash
# Validate generated dbt project
tableau-lineage dbt-validate \
  --dbt-project ./my_dbt_project

# Compare lineage
tableau-lineage dbt-validate \
  --flow flow.tfl \
  --dbt-project ./my_dbt_project \
  --compare-lineage

# Check SQL syntax
tableau-lineage dbt-validate \
  --dbt-project ./my_dbt_project \
  --check-syntax

# Validate references
tableau-lineage dbt-validate \
  --dbt-project ./my_dbt_project \
  --check-refs

# Compare outputs (requires database connection)
tableau-lineage compare-outputs \
  --tableau-flow flow.tfl \
  --dbt-project ./my_dbt_project \
  --sample-size 1000 \
  --tolerance 0.001 \
  --db-connection "snowflake://..."
```

## Common Workflows

### Workflow 1: Analyze and Document Local Flow

```bash
# Step 1: Analyze the flow
tableau-lineage analyze flow.tfl --output analysis.json

# Step 2: Extract column lineage
tableau-lineage lineage flow.tfl --all-columns --output lineage.json

# Step 3: Generate visualization
tableau-lineage visualize lineage.json --html --output lineage_report.html

# Step 4: Export documentation
tableau-lineage export lineage.json --format markdown --output LINEAGE.md
```

### Workflow 2: Server-Based Full Lineage

```bash
# Step 1: List available flows
tableau-lineage server list-flows \
  --url https://tableau.company.com \
  --project "HR Analytics"

# Step 2: Extract full lineage including downstream
tableau-lineage server full-lineage \
  --url https://tableau.company.com \
  --flow "HR_Contract_Statistics" \
  --include-workbooks \
  --field-level-usage \
  --output full_lineage.json

# Step 3: Visualize
tableau-lineage visualize full_lineage.json --interactive --open-browser

# Step 4: Export to Neo4j for exploration
tableau-lineage export full_lineage.json \
  --format neo4j \
  --neo4j-uri bolt://localhost:7687
```

### Workflow 3: Migrate to dbt

```bash
# Step 1: Analyze flow first
tableau-lineage dbt-migrate flow.tfl --analyze-only --output analysis.json

# Step 2: Review analysis and generate project
tableau-lineage dbt-migrate flow.tfl \
  --output ./my_dbt_project \
  --dialect snowflake \
  --generate-tests \
  --generate-docs

# Step 3: Validate generated code
tableau-lineage dbt-validate \
  --dbt-project ./my_dbt_project \
  --check-syntax \
  --check-refs

# Step 4: Compare lineage
tableau-lineage dbt-validate \
  --flow flow.tfl \
  --dbt-project ./my_dbt_project \
  --compare-lineage

# Step 5: Test run (using dbt directly)
cd my_dbt_project
dbt compile
dbt run --select staging
dbt run --select intermediate
dbt run --select marts
dbt test
```

### Workflow 4: Batch Migration

```bash
# Step 1: Download all flows from server
tableau-lineage server download-all \
  --url https://tableau.company.com \
  --project "HR Analytics" \
  --output ./flows/

# Step 2: Batch migrate to dbt
tableau-lineage dbt-migrate-batch \
  --flows-dir ./flows \
  --output ./complete_dbt_project \
  --dialect snowflake \
  --organize-by-subject

# Step 3: Validate all models
tableau-lineage dbt-validate \
  --dbt-project ./complete_dbt_project \
  --check-all

# Step 4: Generate comprehensive documentation
cd complete_dbt_project
dbt docs generate
dbt docs serve
```

## Advanced Options

### Custom Configuration

```bash
# Use custom config file
tableau-lineage --config custom_config.yaml analyze flow.tfl

# Override specific settings
tableau-lineage analyze flow.tfl \
  --config config.yaml \
  --set lineage.max_depth=15 \
  --set output.pretty_print=false
```

### Filtering and Selection

```bash
# Analyze specific node types only
tableau-lineage analyze flow.tfl \
  --include-types "Aggregate,Join" \
  --output filtered_analysis.json

# Exclude system fields
tableau-lineage lineage flow.tfl \
  --exclude-system-fields \
  --all-columns

# Filter by pattern
tableau-lineage lineage flow.tfl \
  --column-pattern "emp_*" \
  --output employee_lineage.json
```

### Performance Options

```bash
# Parallel processing for batch operations
tableau-lineage dbt-migrate-batch \
  --flows-dir ./flows \
  --output ./dbt_project \
  --parallel 4

# Cache server responses
tableau-lineage server full-lineage \
  --url https://tableau.company.com \
  --flow "HR_Contract_Statistics" \
  --cache-dir ./cache \
  --cache-ttl 3600

# Limit depth for large graphs
tableau-lineage analyze flow.tfl \
  --max-depth 5 \
  --output analysis.json
```

### Output Formatting

```bash
# Pretty-printed JSON
tableau-lineage analyze flow.tfl --output analysis.json --pretty

# Compact JSON
tableau-lineage analyze flow.tfl --output analysis.json --compact

# Include timestamps
tableau-lineage analyze flow.tfl --output analysis.json --timestamp

# Include metadata
tableau-lineage analyze flow.tfl \
  --output analysis.json \
  --include-metadata \
  --metadata-keys "version,author,created_date"
```

## Troubleshooting

### Common Issues

```bash
# Connection errors
tableau-lineage server list-flows \
  --url https://tableau.company.com \
  --debug \
  --verify-ssl false

# Large flow timeout
tableau-lineage analyze huge_flow.tfl \
  --timeout 300 \
  --max-depth 10

# Memory issues with large flows
tableau-lineage analyze huge_flow.tfl \
  --streaming \
  --chunk-size 1000

# Validation errors
tableau-lineage validate flow.tfl \
  --verbose \
  --show-warnings \
  --continue-on-error
```

### Debug Mode

```bash
# Enable debug logging
tableau-lineage --debug analyze flow.tfl

# Save debug log to file
tableau-lineage --debug --log-file debug.log analyze flow.tfl

# Verbose output
tableau-lineage --verbose dbt-migrate flow.tfl --output ./dbt_project
```

## Environment-Specific Examples

### Development

```bash
export TABLEAU_ENV=dev
tableau-lineage --config config.dev.yaml server full-lineage \
  --url https://tableau-dev.company.com \
  --flow "HR_Contract_Statistics"
```

### Staging

```bash
export TABLEAU_ENV=staging
tableau-lineage --config config.staging.yaml server full-lineage \
  --url https://tableau-staging.company.com \
  --flow "HR_Contract_Statistics"
```

### Production

```bash
export TABLEAU_ENV=prod
tableau-lineage --config config.prod.yaml server full-lineage \
  --url https://tableau.company.com \
  --flow "HR_Contract_Statistics"
```
