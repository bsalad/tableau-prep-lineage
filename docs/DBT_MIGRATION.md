# dbt Migration Guide

## Overview

The dbt migration module translates Tableau Prep flows into production-ready dbt projects, preserving business logic and lineage while modernizing your data transformation pipeline.

## Translation Strategy

### Node Type Mapping

| Tableau Prep Node Type | dbt Artifact | Model Layer | Naming Convention |
|------------------------|--------------|-------------|-------------------|
| `LoadSql`, `LoadExcel`, `LoadCsv` | `sources.yml` entry | Source | N/A |
| `SuperTransform` (Clean) | SQL model | Staging | `stg_<source>_<table>` |
| `SuperAggregate`, `Aggregate` | SQL model | Intermediate | `int_<description>` |
| `Join` (all types) | SQL model with CTEs | Intermediate | `int_<joined_entities>` |
| `Union` | SQL model with UNION ALL | Intermediate | `int_<union_description>` |
| `OutputTde`, `OutputHyper` | SQL model | Marts | `fct_*` or `dim_*` |
| Calculated fields | SQL expressions | Inline or macro | N/A |
| Filters | WHERE/HAVING clauses | Inline | N/A |
| Data validations | dbt tests | Tests | N/A |

### Model Layering Strategy

```
Source (Tableau inputs)
    ↓
Staging (stg_*) - Light transformations, type casting, renaming
    ↓
Intermediate (int_*) - Business logic, joins, aggregations
    ↓
Marts (fct_*, dim_*) - Final outputs ready for consumption
```

## Expression Translation

### Tableau Function → SQL Translation

The expression translator handles Tableau-specific functions and converts them to SQL:

```python
# Example mappings (dialect-aware)
IF ... THEN ... ELSE ... END  →  CASE WHEN ... THEN ... ELSE ... END
DATEADD('year', -2, TODAY())  →  DATE_ADD(CURRENT_DATE, INTERVAL -2 YEAR)  [BigQuery]
DATEADD('year', -2, TODAY())  →  DATEADD(year, -2, CURRENT_DATE)          [Snowflake]
ISNULL([field], 'default')    →  COALESCE(field, 'default')
CONTAINS([field], 'text')     →  field LIKE '%text%'
LEFT([field], 5)              →  LEFT(field, 5)
TRIM([field])                 →  TRIM(field)
```

### Complex Expression Example

**Tableau Prep Calculation:**
```
IF [ent_entity_name]="HdM Basel Ltd." THEN "BASEL"
ELSEIF [ent_entity_name]="HdM (UK) Ltd" THEN "960"
ELSEIF [ent_entity_name]="HdM Denmark ApS" THEN "961"
ELSE "BASEL"
END
```

**Generated SQL:**
```sql
case
    when ent_entity_name = 'HdM Basel Ltd.' then 'BASEL'
    when ent_entity_name = 'HdM (UK) Ltd' then '960'
    when ent_entity_name = 'HdM Denmark ApS' then '961'
    else 'BASEL'
end as entity_code
```

## Translation Examples

### Example 1: Aggregate Node

**Tableau Prep Node:**
```json
{
  "nodeType": ".v2018_2_3.SuperAggregate",
  "name": "Agg_target_hours_by_entity_year",
  "beforeActionAnnotations": [{
    "annotationNode": {
      "nodeType": ".v1.RenameColumn",
      "columnName": "wca_target_hours_by_day",
      "rename": "wca_target_hours_by_year"
    }
  }],
  "actionNode": {
    "nodeType": ".v1.Aggregate",
    "groupByFields": [
      {"columnName": "wca_year"},
      {"columnName": "wca_entity"}
    ],
    "aggregateFields": [{
      "columnName": "wca_target_hours_by_year",
      "function": "SUM"
    }]
  }
}
```

**Generated dbt Model:** `models/intermediate/int_target_hours_by_entity_year.sql`
```sql
{{
    config(
        materialized='view',
        tags=['tableau_prep_migration', 'hr_analytics']
    )
}}

with source_data as (
    select * from {{ ref('stg_work_capacity_data') }}
),

renamed as (
    select
        wca_year,
        wca_entity,
        wca_target_hours_by_day as wca_target_hours_by_year
    from source_data
),

aggregated as (
    select
        wca_year,
        wca_entity,
        sum(wca_target_hours_by_year) as wca_target_hours_by_year
    from renamed
    group by
        wca_year,
        wca_entity
)

select * from aggregated
```

**Generated schema.yml:**
```yaml
version: 2

models:
  - name: int_target_hours_by_entity_year
    description: "Aggregates target hours by entity and year (migrated from Tableau Prep)"
    meta:
      tableau_prep_node: "Agg_target_hours_by_entity_year"
      tableau_prep_node_id: "e785a5c4-4391-44ab-91f2-4aed3cb791cd"
      tableau_prep_flow: "HR_Contract_HR_Statistics_DEV"
    columns:
      - name: wca_year
        description: "Work capacity year"
        tests:
          - not_null
      - name: wca_entity
        description: "Entity identifier"
        tests:
          - not_null
      - name: wca_target_hours_by_year
        description: "Sum of target hours for the year"
        tests:
          - not_null
```

### Example 2: Join Node

**Tableau Prep Node:**
```json
{
  "nodeType": ".v1.Join",
  "name": "Join employees with contracts",
  "joinType": "LEFT",
  "leftJoinKeys": ["employee_id"],
  "rightJoinKeys": ["emp_id"]
}
```

**Generated dbt Model:** `models/intermediate/int_employees_with_contracts.sql`
```sql
{{
    config(
        materialized='view',
        tags=['tableau_prep_migration']
    )
}}

with employees as (
    select * from {{ ref('stg_hr_employee') }}
),

contracts as (
    select * from {{ ref('stg_hr_contract') }}
),

joined as (
    select
        employees.*,
        contracts.contract_type,
        contracts.start_date,
        contracts.end_date
    from employees
    left join contracts
        on employees.employee_id = contracts.emp_id
)

select * from joined
```

### Example 3: Union Node

**Tableau Prep Node:**
```json
{
  "nodeType": ".v1.Union",
  "name": "Union all entities",
  "unionType": "ROWS"
}
```

**Generated dbt Model:** `models/intermediate/int_all_entities.sql`
```sql
{{
    config(
        materialized='view',
        tags=['tableau_prep_migration']
    )
}}

with entity_basel as (
    select * from {{ ref('stg_entity_basel') }}
),

entity_uk as (
    select * from {{ ref('stg_entity_uk') }}
),

entity_france as (
    select * from {{ ref('stg_entity_france') }}
),

unioned as (
    select * from entity_basel
    union all
    select * from entity_uk
    union all
    select * from entity_france
)

select * from unioned
```

## Advanced Features

### 1. Incremental Models

The translator detects patterns that suggest incremental materialization:

**Detection Criteria:**
- Output node with append mode
- Date/timestamp filters for recent data
- Existence of unique key fields

**Generated Incremental Model:**
```sql
{{
    config(
        materialized='incremental',
        unique_key='id',
        on_schema_change='fail'
    )
}}

select * from {{ ref('source_model') }}

{% if is_incremental() %}
    where updated_at > (select max(updated_at) from {{ this }})
{% endif %}
```

### 2. dbt Macros for Tableau Functions

**Generated Macro:** `macros/tableau_prep_functions.sql`
```sql
{% macro tableau_dateadd(interval, number, date_field) %}
    {% if target.type == 'snowflake' %}
        dateadd({{ interval }}, {{ number }}, {{ date_field }})
    {% elif target.type == 'bigquery' %}
        date_add({{ date_field }}, interval {{ number }} {{ interval }})
    {% elif target.type == 'postgres' %}
        {{ date_field }} + interval '{{ number }} {{ interval }}'
    {% elif target.type == 'redshift' %}
        dateadd({{ interval }}, {{ number }}, {{ date_field }})
    {% endif %}
{% endmacro %}

{% macro tableau_contains(field, substring) %}
    {{ field }} like '%{{ substring }}%'
{% endmacro %}

{% macro tableau_isnull(field, default_value) %}
    coalesce({{ field }}, {{ default_value }})
{% endmacro %}
```

### 3. Auto-Generated Tests

**From Tableau Prep validations:**

```yaml
# Auto-generated from RemoveColumns action (implies these fields aren't needed)
# Auto-generated from Aggregate (implies grouping keys should be unique in combination)
# Auto-generated from Join keys (implies referential integrity)

models:
  - name: int_target_hours_by_entity_year
    columns:
      - name: wca_year
        tests:
          - not_null
      - name: wca_entity
        tests:
          - not_null
      - name: wca_target_hours_by_year
        tests:
          - not_null
          
  - name: int_employees_with_contracts
    tests:
      - dbt_utils.unique_combination_of_columns:
          combination_of_columns:
            - employee_id
            - contract_start_date
```

**From Remap operations:**
```yaml
# Generated custom test for value mappings
models:
  - name: stg_entity
    columns:
      - name: entity_code
        tests:
          - accepted_values:
              values: ['BASEL', '960', '961', '985', '956', '972', '970', '954']
```

### 4. Lineage Metadata Preservation

Every generated model includes metadata linking back to the original Tableau Prep flow:

```yaml
meta:
  tableau_prep_flow: "HR_Contract_HR_Statistics_DEV"
  tableau_prep_flow_id: "abc123-def456"
  tableau_prep_node: "Agg_target_hours_by_entity_year"
  tableau_prep_node_id: "e785a5c4-4391-44ab-91f2-4aed3cb791cd"
  tableau_prep_node_type: "SuperAggregate"
  migrated_date: "2025-12-06"
  upstream_tableau_nodes:
    - "node_id_1"
    - "node_id_2"
  column_lineage:
    wca_target_hours_by_year:
      source_column: "wca_target_hours_by_day"
      transformations:
        - type: "rename"
        - type: "aggregate"
          function: "sum"
```

## SQL Dialect Support

### Snowflake
```sql
-- Date functions
dateadd(year, -2, current_date)
datediff(day, start_date, end_date)

-- String functions
concat(field1, field2)
split_part(field, ',', 1)
```

### BigQuery
```sql
-- Date functions
date_add(current_date, interval -2 year)
date_diff(end_date, start_date, day)

-- String functions
concat(field1, field2)
split(field, ',')[offset(0)]
```

### PostgreSQL
```sql
-- Date functions
current_date + interval '-2 year'
end_date - start_date

-- String functions
field1 || field2
split_part(field, ',', 1)
```

### Redshift
```sql
-- Date functions
dateadd(year, -2, current_date)
datediff(day, start_date, end_date)

-- String functions
field1 || field2
split_part(field, ',', 1)
```

## Generated Project Configuration

### dbt_project.yml
```yaml
name: 'tableau_prep_migration'
version: '1.0.0'
config-version: 2

profile: 'default'

model-paths: ["models"]
analysis-paths: ["analyses"]
test-paths: ["tests"]
seed-paths: ["seeds"]
macro-paths: ["macros"]
snapshot-paths: ["snapshots"]

target-path: "target"
clean-targets:
  - "target"
  - "dbt_packages"

models:
  tableau_prep_migration:
    staging:
      +materialized: view
      +tags: ['staging']
    intermediate:
      +materialized: view
      +tags: ['intermediate']
    marts:
      +materialized: table
      +tags: ['marts']

vars:
  # Original Tableau Prep flow metadata
  tableau_prep_flow_name: "HR_Contract_HR_Statistics_DEV"
  migration_date: "2025-12-06"
```

### sources.yml
```yaml
version: 2

sources:
  - name: hr_source
    description: "HR data from Tableau Prep flow inputs"
    database: production
    schema: public
    tables:
      - name: hr_timesheet_sheet_sheet
        description: "Timesheet data (migrated from Tableau Prep)"
        meta:
          tableau_prep_node_id: "b47568e4-fa44-4608-8b98-9ebd39a658ec"
        columns:
          - name: id
            description: "Timesheet ID"
            tests:
              - unique
              - not_null
          - name: employee_id
            description: "Employee identifier"
            tests:
              - not_null
          - name: date_from
            description: "Period start date"
          - name: date_to
            description: "Period end date"
            
      - name: hr_employee
        description: "Employee master data"
        meta:
          tableau_prep_node_id: "e5ef980e-3081-4cff-8e1c-ad0dd0967745"
        columns:
          - name: id
            description: "Employee ID"
            tests:
              - unique
              - not_null
```

## Migration Workflow

### Step 1: Analyze Flow
```bash
tableau-lineage dbt-migrate flow.tfl \
  --analyze-only \
  --output analysis_report.json
```

### Step 2: Generate dbt Project
```bash
tableau-lineage dbt-migrate flow.tfl \
  --output ./my_dbt_project \
  --dialect snowflake \
  --generate-tests \
  --generate-docs
```

### Step 3: Review Generated Code
```bash
cd my_dbt_project
dbt compile
dbt parse
```

### Step 4: Validate SQL
```bash
tableau-lineage dbt-validate \
  --dbt-project ./my_dbt_project \
  --check-syntax \
  --check-refs
```

### Step 5: Test Run
```bash
cd my_dbt_project
dbt run --select staging
dbt run --select intermediate
dbt run --select marts
dbt test
```

### Step 6: Compare Results (Optional)
```bash
tableau-lineage compare-outputs \
  --tableau-flow flow.tfl \
  --dbt-project ./my_dbt_project \
  --sample-size 1000 \
  --tolerance 0.001
```

## Best Practices

### 1. Model Naming
- Use consistent prefixes: `stg_`, `int_`, `fct_`, `dim_`
- Make names descriptive and business-friendly
- Follow your organization's naming conventions

### 2. Materialization Strategy
- **Staging**: Views (light transformations)
- **Intermediate**: Views (unless very heavy queries)
- **Marts**: Tables (query performance)
- **Large datasets**: Consider incremental

### 3. Testing
- Add tests for all key columns
- Test referential integrity for joins
- Validate business rules from Tableau Prep

### 4. Documentation
- Document purpose of each model
- Preserve Tableau Prep metadata
- Add column descriptions

### 5. Performance
- Add appropriate indexes in final tables
- Use incremental models for large time-series data
- Partition large tables appropriately

## Limitations & Considerations

### Current Limitations
1. Complex custom SQL in Tableau Prep may require manual review
2. Some Tableau-specific functions may need custom macro implementation
3. Performance characteristics may differ between Tableau Prep and dbt

### Manual Review Recommended
- Custom SQL transformations
- Complex nested calculations
- Performance-critical models
- Data quality validations

### Post-Migration Steps
1. Review all generated SQL for accuracy
2. Add additional tests as needed
3. Optimize materializations for your data volume
4. Update connection profiles for your environment
5. Set up CI/CD for dbt runs
6. Document any manual changes made
